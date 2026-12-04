package api

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/lakeside/rewards/internal/rewards"
)

func newTestServer(t *testing.T) http.Handler {
	t.Helper()
	clock := &rewards.FixedClock{At: time.Date(2026, 3, 20, 12, 0, 0, 0, time.UTC)}
	return New(rewards.NewService(rewards.NewStore(), clock))
}

func call(t *testing.T, h http.Handler, method, path, body string) (int, map[string]any) {
	t.Helper()
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	var out map[string]any
	_ = json.Unmarshal(rec.Body.Bytes(), &out)
	return rec.Code, out
}

func TestMemberLifecycle(t *testing.T) {
	h := newTestServer(t)
	if code, _ := call(t, h, "POST", "/members", `{"id":"M-7","name":"Ana"}`); code != 201 {
		t.Fatalf("create: %d", code)
	}
	if code, body := call(t, h, "POST", "/members", `{"id":"M-7","name":"Ana"}`); code != 409 || body["error"] != "member_exists" {
		t.Fatalf("duplicate member: %d %v", code, body)
	}
	code, body := call(t, h, "POST", "/members/M-7/purchases",
		`{"purchaseId":"P-1","amountCents":4250,"category":"dining","date":"2026-03-19"}`)
	if code != 201 || body["pointsEarned"].(float64) != 126 {
		t.Fatalf("earn: %d %v", code, body)
	}
	code, body = call(t, h, "GET", "/members/M-7", "")
	if code != 200 || body["pointsBalance"].(float64) != 126 {
		t.Fatalf("get: %d %v", code, body)
	}
}

func TestErrorsAreJSON(t *testing.T) {
	h := newTestServer(t)
	if code, body := call(t, h, "GET", "/members/NOPE", ""); code != 404 || body["error"] != "not_found" {
		t.Fatalf("got %d %v", code, body)
	}
	if code, body := call(t, h, "POST", "/members", `{"id":`); code != 400 || body["error"] != "bad_json" {
		t.Fatalf("got %d %v", code, body)
	}
}
