package units

import "errors"

type Unit struct {
	id     string
	active bool
}

func NewUnit(id string) (*Unit, error) {
	if id == "" {
		return nil, errors.New("empty id")
	}
	return &Unit{id: id}, nil
}

func (u *Unit) ID() string {
	return u.id
}

func (u *Unit) Active() bool {
	return u.active
}

func (u *Unit) Activate() error {
	if u.active {
		return errors.New("already active")
	}
	u.active = true
	return nil
}
