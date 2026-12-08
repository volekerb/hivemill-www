package hm

import (
 "net/http"
 "net/http/httptest"
 "os"
 "os/signal"
 "syscall"
 "testing"
 "time"
)

// Uses the release's own screenshot fixtures and production handlers. No live
// factory, credentials, subprocess tools or machine probes are available.
func TestPublicConsoleDemo(t *testing.T) {
 ready := os.Getenv("PUBLIC_DEMO_READY")
 if ready == "" { t.Skip("public demo only") }
 demo := shotDemo(t)
 state := demo.h.(*obsServer)
 state.self, state.selfAt = readings(1604, 31, Load{6.45, 8}), time.Now().Add(time.Hour)
 ordinary := &shotServer{h:demo.h, sess:demo.login()}
 machines, ms := machinesV2Fixture(t)
 machines.selfAt = time.Now().Add(time.Hour)
 rig := &consoleRig{t:t, r:machines.r, sq:ms, h:machines}
 machine := &shotServer{h:machines, sess:rig.login()}
 server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter,r *http.Request){
  if r.Method != "GET" && r.Method != "HEAD" { http.Error(w,"Read-only demo",405); return }
  if r.URL.Path == "/machines" { machine.ServeHTTP(w,r); return }
  ordinary.ServeHTTP(w,r)
 }))
 defer server.Close()
 if err := os.WriteFile(ready, []byte(server.URL),0600); err != nil { t.Fatal(err) }
 stop := make(chan os.Signal,1)
 signal.Notify(stop,syscall.SIGTERM,syscall.SIGINT)
 defer signal.Stop(stop)
 <-stop
}
