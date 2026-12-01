import json

import httpx
import pytest
from pydantic import SecretStr

from homespace_ai.application import listing_moderation as lm
from homespace_ai.application.listing_moderation_worker import ListingModerationWorker
from homespace_ai.clients.jev import JevClient
from homespace_ai.core.config import get_settings


def listing(**changes):
    item = {"listingId": "L1", "reviewKey": "k1", "kind": "NEW", "category": "ROOM", "wardId": "26734",
            "ownerVerified": True, "imageCount": 4, "title": "Phòng trọ gần chợ Bến Thành, có gác lửng",
            "description": "Phòng sạch sẽ, thoáng mát, có cửa sổ, giờ giấc tự do.", "projectName": None,
            "block": None, "unitCode": "A-12.05.01", "area": 25, "price": 4500000, "priceUnit": "MONTH",
            "electricity": {"mode": "PER_KWH", "rate": 3500}, "water": {"mode": "PER_M3", "rate": 20000},
            "assets": [{"name": "Máy lạnh", "note": None}], "customAmenities": ["Wifi"],
            "customFees": [{"name": "Phí rác", "amount": 20000}],
            "policyNotes": {"pets": "Không nuôi thú cưng", "overnight": "22:00-06:00", "smoking": None}}
    return {**item, **changes}


# --- hard rules ---------------------------------------------------------------------------------------------------

def test_clean_listing_passes_every_hard_rule():
    assert lm.hard_rules(listing(), {"low": 3000000, "high": 5000000}) == []


@pytest.mark.parametrize("text", ["Gọi 0912345678", "LH 0912 345 678", "sđt 0912.345.678", "+84 912 345 678",
                                  "84912345678", "mail an@gmail.com", "xem https://x.vn", "www.nha.com",
                                  "Zalo em nhé", "inbox facebook", "fb.com/an"])
def test_r1_contact_details_in_any_free_text(text):
    assert lm.hard_rules(listing(description=text), None) == [lm.at(lm.R_CONTACT, "Mô tả")]
    assert lm.at(lm.R_CONTACT, "Nội quy & chính sách") in lm.hard_rules(listing(policyNotes={"pets": text}), None)


def test_r1_prices_and_codes_are_not_phones():
    assert lm.hard_rules(listing(description="Giá 4.500.000 đ, cọc 9000000, diện tích 25m2"), None) == []


@pytest.mark.parametrize("text", ["aaaaaaaa", "Phòng đẹppppp", "ababababab", "hahaha haha"])
def test_r2_gibberish(text):
    assert lm.hard_rules(listing(title=text), None) == [lm.at(lm.R_GIBBERISH, "Tiêu đề")]


def test_r3_price_far_from_estimate_and_skipped_without_estimate():
    estimate = {"low": 3000000, "high": 5000000}
    assert lm.hard_rules(listing(price=1400000), estimate) == [lm.R_PRICE]
    assert lm.hard_rules(listing(price=10000001), estimate) == [lm.R_PRICE]
    assert lm.hard_rules(listing(price=1500000), estimate) == lm.hard_rules(listing(price=10000000), estimate) == []
    assert lm.hard_rules(listing(price=1), None) == []


def test_r4_utility_rates_only_when_per_unit():
    assert lm.hard_rules(listing(electricity={"mode": "PER_KWH", "rate": 4001}), None) == [lm.R_UTILITY]
    assert lm.hard_rules(listing(water={"mode": "PER_M3", "rate": 40001}), None) == [lm.R_UTILITY]
    assert lm.hard_rules(listing(water={"mode": "PER_PERSON_MONTH", "rate": 100000}, electricity=None), None) == []


@pytest.mark.parametrize("text", ["Chủ nhà đéo tiếp khách nghèo", "Phòng đẹp vcl", "ĐỊT mẹ ồn ào"])
def test_vulgar_words_are_caught_without_jev(text):
    assert lm.hard_rules(listing(description=text), None) == [lm.at(lm.R_VULGAR, "Mô tả")]


def test_vulgar_rule_ignores_normal_words_that_contain_the_letters():
    for text in ["Phòng có lồng chim, gần chợ Đụn", "Cửa cuốn điện, đều đặn dọn rác", "Gần đình Điếm, cặp sách để kệ"]:
        assert not any(r.startswith(lm.R_VULGAR[:-1]) for r in lm.hard_rules(listing(description=text), None)), text


def test_reasons_name_every_offending_field_once():
    item = listing(title="Phòng đẹp vcl", description="đéo tiếp", assets=[{"name": "Quạt", "note": "vcl"}, {"name": "vkl"}])
    assert lm.hard_rules(item, None) == ["Nội dung có từ ngữ thô tục, phản cảm (ở: Tiêu đề, Mô tả, Tài sản bàn giao)."]


def test_r5_no_image_and_defensive_nulls():
    assert lm.hard_rules(listing(imageCount=0), None) == [lm.R_NO_IMAGE]
    nulls = {key: None for key in listing()}
    assert lm.hard_rules(nulls, None) == [lm.R_NO_IMAGE]


# --- decision table -----------------------------------------------------------------------------------------------

def answers(kind="ROOM", confidence=0.9, **nouls):
    result = {qid: {"noul": nouls.get(qid, 0.02)} for qid in lm.NOUL}
    result["kind"] = {"choice": kind, "confidence": confidence, "probabilities": {}}
    result["quality"] = None  # informational only
    return result


def test_approve_only_when_every_check_is_clean():
    assert lm.decide("ROOM", answers()) == ("APPROVE", [])


@pytest.mark.parametrize("qid", list(lm.NOUL))
def test_each_noul_threshold(qid):
    assert lm.decide("ROOM", answers(**{qid: 0.099}))[0] == "APPROVE"
    verdict, reasons = lm.decide("ROOM", answers(**{qid: 0.1}))
    assert verdict == "MANUAL" and reasons[0].startswith("AI nghi ngờ") and lm.NOUL[qid][1] in reasons[0]
    assert lm.decide("ROOM", answers(**{qid: 0.71}))[1][0].startswith("AI phát hiện")


def test_kind_mismatch_unknown_and_low_confidence_go_manual():
    assert "căn hộ" in lm.decide("ROOM", answers(kind="APARTMENT"))[1][0]
    assert lm.decide("ROOM", answers(kind="UNKNOWN"))[0] == "MANUAL"
    assert lm.decide("ROOM", answers(confidence=0.79)) == ("MANUAL", ["AI chưa chắc chắn về loại hình của tin."])
    verdict, reasons = lm.decide("ROOM", answers(kind="HOUSE", scam=0.5, contact=0.9))
    assert verdict == "MANUAL" and len(reasons) == 3


def test_jev_silent_posts_nothing_and_unparsable_answer_goes_manual():
    assert lm.decide("ROOM", None) is None
    assert lm.decide("ROOM", {}) == ("MANUAL", [lm.R_AI_FAILED])
    assert lm.decide("ROOM", {**answers(), "scam": None}) == ("MANUAL", [lm.R_AI_FAILED])


def test_state_is_text_without_ids_or_declared_category():
    state = lm.moderation_state(listing())
    assert isinstance(state, str) and "L1" not in state and "k1" not in state and "ROOM" not in state
    assert json.loads(state)["title"].startswith("Phòng trọ")


# --- JevClient.ask -------------------------------------------------------------------------------------------------

def jev(handler, **update):
    settings = get_settings().model_copy(update={"jev_enabled": True, "jev_api_key": SecretStr("k"),
                                                 "jev_max_requests_per_day": 100, **update})
    calls = []

    def record(request):
        calls.append(request)
        return handler(request)

    return JevClient(settings, transport=httpx.MockTransport(record)), calls


def reply(cost=0, **answers_):
    return {"billing": {"cost": cost}, "answers": answers_}


QS = {"g": {"type": "noul"}, "k": {"type": "choice", "criteria": {"ROOM": "x"}}, "q": {"type": "score"}}


async def test_ask_parses_noul_choice_and_score_and_sends_text_state():
    client, calls = jev(lambda r: httpx.Response(200, json=reply(
        g={"type": "noul", "noul": 0.03}, k={"type": "choice", "choice": "ROOM", "confidence": 0.9,
                                              "probabilities": {"ROOM": 0.9}},
        q={"type": "score", "score": 2, "confidence": 0.6})))
    result = await client.ask("{\"title\":\"x\"}", QS)
    assert result == {"g": {"noul": 0.03}, "k": {"choice": "ROOM", "confidence": 0.9, "probabilities": {"ROOM": 0.9}},
                      "q": {"score": 2.0, "confidence": 0.6}}
    body = json.loads(calls[0].content)
    assert body["state"] == "{\"title\":\"x\"}" and body["questions"] == QS


async def test_ask_marks_bad_answers_none_and_returns_none_when_off_or_billed():
    client, _ = jev(lambda r: httpx.Response(200, json=reply(g={"type": "noul", "noul": 3}, k={"type": "score"})))
    assert await client.ask("s", QS) == {"g": None, "k": None, "q": None}
    client, calls = jev(lambda r: httpx.Response(200, json=reply(cost=0.01, g={"type": "noul", "noul": 0})))
    assert await client.ask("s", QS) is None and client.disabled_reason == "billed"
    assert await client.ask("t", QS) is None and len(calls) == 1
    client, calls = jev(lambda r: httpx.Response(200), jev_enabled=False)
    assert await client.ask("s", QS) is None and calls == []
    client, calls = jev(lambda r: httpx.Response(200, json=reply()), jev_max_requests_per_day=0)
    assert await client.ask("s", QS) is None and calls == []


# --- worker --------------------------------------------------------------------------------------------------------

class FakeJev:
    status = "ok"

    def __init__(self, result):
        self.result, self.calls = result, 0

    async def ask(self, state, questions):
        self.calls += 1
        return self.result


def core(items, post_status=None):
    posts = []

    def handler(request):
        if request.url.path.endswith("/apps/HS-CORE-API"):
            return httpx.Response(200, json={"application": {"instance": [
                {"status": "UP", "ipAddr": "10.0.0.5", "port": {"$": 8081, "@enabled": "true"}}]}})
        assert request.url.host == "10.0.0.5" and request.headers["x-internal-secret"] == "s3cret"
        if request.method == "GET":
            assert request.url.path == "/internal/listings/ai-review-queue" and request.url.params["limit"] == "10"
            return httpx.Response(200, json={"result": items})
        listing_id = request.url.path.split("/")[3]
        posts.append((listing_id, json.loads(request.content)))
        status = (post_status or {}).get(listing_id, 200)
        return httpx.Response(status, json={"result": {"applied": False, "status": "PENDING"}})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), posts


def worker(client, jev_client, mode="shadow"):
    settings = get_settings().model_copy(update={"listing_ai_review_mode": mode, "gateway_internal_secret": "s3cret",
                                                 "jev_model": "jev-1.13-free"})
    return ListingModerationWorker(settings, jev_client, client, estimate=lambda item: None)


async def test_worker_posts_verdicts_and_keeps_going_after_conflict_and_bad_items():
    items = [listing(listingId="A", reviewKey="ka"), "not-a-dict", listing(listingId="B", reviewKey="kb", imageCount=0),
             listing(listingId="C", reviewKey="kc")]
    client, posts = core(items, post_status={"A": 409})
    fake = FakeJev(answers())
    w = worker(client, fake)
    await w.tick()
    assert [p[0] for p in posts] == ["A", "B", "C"] and w.status == "shadow:ok"
    assert posts[0][1] == {"reviewKey": "ka", "verdict": "APPROVE", "autoApply": False, "reasons": [],
                           "model": "jev-1.13-free"}
    assert posts[1][1] == {"reviewKey": "kb", "verdict": "MANUAL", "autoApply": False, "reasons": [lm.R_NO_IMAGE],
                           "model": "rules"}
    assert fake.calls == 2  # the hard-rule failure skipped Jev


async def test_worker_auto_mode_applies_and_silent_jev_posts_nothing():
    client, posts = core([listing()])
    await worker(client, FakeJev(answers()), mode="auto").tick()
    assert posts[0][1]["autoApply"] is True
    client, posts = core([listing()])
    await worker(client, FakeJev(None)).tick()
    assert posts == []


async def test_worker_survives_core_down():
    client = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(503)))
    w = worker(client, FakeJev(answers()))
    await w.tick()
    assert w.status == "shadow:core_unreachable"


def test_decomposed_vietnamese_is_normalised_before_the_word_rules():
    import unicodedata
    nfd = unicodedata.normalize("NFD", "Phòng đẹp, ai chê thì đéo tiếp")
    assert lm.hard_rules(listing(description=nfd), None) == [lm.at(lm.R_VULGAR, "Mô tả")]


# --- owner pre-check endpoint -------------------------------------------------------------------------------------

@pytest.fixture
def precheck(monkeypatch):
    from httpx import ASGITransport, AsyncClient

    from homespace_ai.api.v1 import listing_precheck
    from homespace_ai.core.security import UserContext, get_current_user
    from homespace_ai.main import app

    state = {"answers": None}

    class FakeJev:
        status = "ok"

        async def ask(self, state_text, questions):
            return state["answers"]

    monkeypatch.setattr(listing_precheck, "get_jev", lambda settings: FakeJev())
    monkeypatch.setattr(listing_precheck, "price_estimate", lambda item: None)
    app.dependency_overrides[get_current_user] = lambda: UserContext(**{"X-User-Id": "owner", "X-User-Role": "USER"})
    yield AsyncClient(transport=ASGITransport(app=app), base_url="http://test"), state
    app.dependency_overrides.clear()


def _form(**changes):
    item = {key: value for key, value in listing(**changes).items() if key not in {"listingId", "reviewKey", "kind"}}
    return item


async def test_precheck_blocks_on_rules_and_bad_jev_answers_but_lets_submit_when_ai_is_down(precheck):
    client, state = precheck
    clean = {qid: {"noul": 0.01} for qid in lm.NOUL}
    async with client:
        bad = await client.post("/agent/listings/precheck", json=_form(description="Phòng đẹp vcl"))
        assert bad.json()["result"] == {"verdict": "MANUAL", "reasons": [lm.at(lm.R_VULGAR, "Mô tả")]}

        state["answers"] = {**clean, "scam": {"noul": 0.9}, "kind": {"choice": "ROOM", "confidence": 0.95}}
        scam = (await client.post("/agent/listings/precheck", json=_form())).json()["result"]
        assert scam["verdict"] == "MANUAL" and "lừa đảo" in scam["reasons"][0]

        state["answers"] = {**clean, "kind": {"choice": "ROOM", "confidence": 0.95}}
        assert (await client.post("/agent/listings/precheck", json=_form())).json()["result"] == {"verdict": "APPROVE", "reasons": []}

        state["answers"] = None  # Jev off / over quota / failing: never block posting
        assert (await client.post("/agent/listings/precheck", json=_form())).json()["result"]["verdict"] == "UNAVAILABLE"

        assert (await client.post("/agent/listings/precheck", json={"title": "x"})).status_code == 422
