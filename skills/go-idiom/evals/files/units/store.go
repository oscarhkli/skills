package units

type Store struct {
	units []*Unit
}

func (s *Store) Add(u *Unit) {
	s.units = append(s.units, u)
}

func (s *Store) Active() []*Unit {
	var out []*Unit
	for _, u := range s.units {
		if u.active {
			out = append(out, u)
		}
	}
	return out
}
