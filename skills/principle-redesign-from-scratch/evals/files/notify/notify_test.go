package notify

import "testing"

func TestSendRejectsUnknownKind(t *testing.T) {
	if err := Send("fax", Message{}); err == nil {
		t.Fatal("want error")
	}
}
