// Runs the level tests in tests/ against your type. You don't need to edit this file.
//
//	go run .        every level in tests/
//	go run . 2      only tests/level2.txt
//
// Each test line is one call: `op arg1 arg2 ... -> expected`. A line without `->` is a call whose
// result is not checked. `## name` starts a new test case with a fresh value from newSubject()
// (see factory.go). Operation names map to exported methods (set_with_ttl -> SetWithTtl), and
// arguments are converted to the method's parameter types (int, int64, string, bool). A method may
// return nothing, one value, or (value, ok): ok == false prints as `null`. Results are compared as
// text: booleans are `true`/`false`.
package main

import (
	"bufio"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"sort"
	"strconv"
	"strings"
)

type step struct {
	line     int
	op       string
	args     []string
	expected *string
	text     string
}

type testCase struct {
	name  string
	steps []step
}

func parse(path string) ([]*testCase, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	var cases []*testCase
	var current *testCase
	scanner := bufio.NewScanner(f)
	number := 0
	for scanner.Scan() {
		number++
		line := strings.TrimSpace(scanner.Text())
		if line == "" || (strings.HasPrefix(line, "#") && !strings.HasPrefix(line, "## ")) {
			continue
		}
		if strings.HasPrefix(line, "## ") {
			current = &testCase{name: strings.TrimSpace(line[3:])}
			cases = append(cases, current)
			continue
		}
		if current == nil {
			current = &testCase{name: "(unnamed)"}
			cases = append(cases, current)
		}
		call := line
		var expected *string
		if strings.HasSuffix(line, " ->") {
			call = line[:len(line)-3]
			empty := ""
			expected = &empty
		} else if at := strings.Index(line, " -> "); at >= 0 {
			call = line[:at]
			value := strings.TrimSpace(line[at+4:])
			expected = &value
		}
		parts := strings.Fields(call)
		current.steps = append(current.steps, step{number, parts[0], parts[1:], expected, line})
	}
	return cases, scanner.Err()
}

func pascal(op string) string {
	parts := strings.Split(op, "_")
	for i, p := range parts {
		if p != "" {
			parts[i] = strings.ToUpper(p[:1]) + p[1:]
		}
	}
	return strings.Join(parts, "")
}

func format(v reflect.Value) string {
	switch v.Kind() {
	case reflect.Bool:
		return strconv.FormatBool(v.Bool())
	case reflect.Int, reflect.Int8, reflect.Int16, reflect.Int32, reflect.Int64:
		return strconv.FormatInt(v.Int(), 10)
	case reflect.String:
		return v.String()
	case reflect.Ptr, reflect.Interface:
		if v.IsNil() {
			return "null"
		}
		return format(v.Elem())
	default:
		return fmt.Sprint(v.Interface())
	}
}

func convert(arg string, t reflect.Type) (reflect.Value, error) {
	switch t.Kind() {
	case reflect.Int, reflect.Int64, reflect.Int32:
		n, err := strconv.ParseInt(arg, 10, 64)
		if err != nil {
			return reflect.Value{}, err
		}
		return reflect.ValueOf(n).Convert(t), nil
	case reflect.Bool:
		b, err := strconv.ParseBool(arg)
		return reflect.ValueOf(b), err
	default:
		return reflect.ValueOf(arg), nil
	}
}

func call(m reflect.Value, args []reflect.Value) (out []reflect.Value, panicked interface{}) {
	defer func() { panicked = recover() }()
	return m.Call(args), nil
}

func runCase(tc *testCase) string {
	subject := reflect.ValueOf(newSubject())
	for _, st := range tc.steps {
		where := fmt.Sprintf("line %d: %s", st.line, st.text)
		name := pascal(st.op)
		m := subject.MethodByName(name)
		if !m.IsValid() {
			return fmt.Sprintf("%s\n        method %s() not found (not written yet?)", where, name)
		}
		if m.Type().NumIn() != len(st.args) {
			return fmt.Sprintf("%s\n        %s() takes %d arguments, the test passes %d", where, name, m.Type().NumIn(), len(st.args))
		}
		args := make([]reflect.Value, len(st.args))
		for i, a := range st.args {
			v, err := convert(a, m.Type().In(i))
			if err != nil {
				return fmt.Sprintf("%s\n        could not convert %q: %v", where, a, err)
			}
			args[i] = v
		}
		out, panicked := call(m, args)
		if panicked != nil {
			return fmt.Sprintf("%s\n        panicked: %v", where, panicked)
		}
		got := "null"
		switch {
		case len(out) == 1:
			got = format(out[0])
		case len(out) == 2 && out[1].Kind() == reflect.Bool:
			if out[1].Bool() {
				got = format(out[0])
			}
		}
		if st.expected != nil && got != *st.expected {
			return fmt.Sprintf("%s\n        expected '%s', got '%s'", where, *st.expected, got)
		}
	}
	return ""
}

func main() {
	files, _ := filepath.Glob(filepath.Join("tests", "level*.txt"))
	sort.Strings(files)
	if len(os.Args) > 1 {
		var only []string
		for _, f := range files {
			if filepath.Base(f) == "level"+os.Args[1]+".txt" {
				only = append(only, f)
			}
		}
		files = only
	}
	total, passedTotal := 0, 0
	for _, file := range files {
		cases, err := parse(file)
		if err != nil {
			fmt.Println(err)
			os.Exit(1)
		}
		passed := 0
		fmt.Println(filepath.Base(file))
		for _, tc := range cases {
			if failure := runCase(tc); failure == "" {
				passed++
				fmt.Printf("  PASS  %s\n", tc.name)
			} else {
				fmt.Printf("  FAIL  %s\n        %s\n", tc.name, failure)
			}
		}
		stem := strings.TrimSuffix(filepath.Base(file), ".txt")
		fmt.Printf("%s: %d/%d cases passed\n\n", stem, passed, len(cases))
		total += len(cases)
		passedTotal += passed
	}
	fmt.Printf("TOTAL: %d/%d cases passed\n", passedTotal, total)
	if passedTotal != total || total == 0 {
		os.Exit(1)
	}
}
