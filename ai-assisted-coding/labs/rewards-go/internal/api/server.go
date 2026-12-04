// Package api exposes the rewards service over HTTP (Go 1.22 method patterns).
package api

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"

	"github.com/lakeside/rewards/internal/rewards"
)

type server struct {
	svc *rewards.Service
}

// New returns the HTTP handler for the rewards API.
func New(svc *rewards.Service) http.Handler {
	s := &server{svc: svc}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("POST /members", s.createMember)
	mux.HandleFunc("GET /members/{id}", s.getMember)
	mux.HandleFunc("POST /members/{id}/purchases", s.earn)
	return mux
}

func (s *server) createMember(w http.ResponseWriter, r *http.Request) {
	var m rewards.Member
	if !decode(w, r, &m) {
		return
	}
	created, err := s.svc.CreateMember(m)
	if err != nil {
		writeError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, created)
}

func (s *server) getMember(w http.ResponseWriter, r *http.Request) {
	view, err := s.svc.Member(r.PathValue("id"))
	if err != nil {
		writeError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, view)
}

func (s *server) earn(w http.ResponseWriter, r *http.Request) {
	var p rewards.Purchase
	if !decode(w, r, &p) {
		return
	}
	result, err := s.svc.Earn(r.PathValue("id"), p)
	if err != nil {
		writeError(w, err)
		return
	}
	status := http.StatusCreated
	if result.Duplicate {
		status = http.StatusOK
	}
	writeJSON(w, status, result)
}

// --- helpers

func decode(w http.ResponseWriter, r *http.Request, into any) bool {
	if err := json.NewDecoder(r.Body).Decode(into); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "bad_json", "message": err.Error()})
		return false
	}
	return true
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if err := json.NewEncoder(w).Encode(v); err != nil {
		log.Printf("write response: %v", err)
	}
}

func writeError(w http.ResponseWriter, err error) {
	var e *rewards.Error
	if errors.As(err, &e) {
		writeJSON(w, e.Status, map[string]string{"error": e.Code, "message": e.Message})
		return
	}
	log.Printf("internal error: %v", err)
	writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "internal", "message": "something went wrong"})
}
