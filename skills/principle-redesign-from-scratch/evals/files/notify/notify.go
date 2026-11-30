package notify

import "fmt"

type Message struct {
	To   string
	Body string
}

var SMTPHost = "localhost"

func Send(kind string, m Message) error {
	switch kind {
	case "email":
		return sendEmail(m)
	default:
		return fmt.Errorf("unknown kind %q", kind)
	}
}

func sendEmail(m Message) error {
	_ = SMTPHost
	return nil
}
