import java.io.IOException;
import java.io.Reader;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

/**
 * Runs the level tests in tests/ against your class. You don't need to edit this file.
 *
 * <pre>
 *   javac -d .build *.java && java -cp .build RunTests        (or: python ../../pair-programming/pair.py check)
 *   java -cp .build RunTests 2                                (only tests/level2.txt)
 * </pre>
 *
 * Each test line is one call: {@code op arg1 arg2 ... -> expected}. A line without {@code ->} is a
 * call whose result is not checked. {@code ## name} starts a new test case with a fresh object.
 * Operation names map to camelCase methods (set_with_ttl becomes setWithTtl), and arguments are
 * converted to the method's parameter types (int, long, String). Results are compared as text:
 * null is {@code null}, booleans are {@code true}/{@code false}.
 */
public class RunTests {
    static final class Step {
        final int line;
        final String op;
        final String[] args;
        final String expected;
        final String text;

        Step(int line, String op, String[] args, String expected, String text) {
            this.line = line;
            this.op = op;
            this.args = args;
            this.expected = expected;
            this.text = text;
        }
    }

    static final class TestCase {
        final String name;
        final List<Step> steps = new ArrayList<>();

        TestCase(String name) {
            this.name = name;
        }
    }

    static List<TestCase> parse(Path file) throws IOException {
        List<TestCase> cases = new ArrayList<>();
        TestCase current = null;
        List<String> lines = Files.readAllLines(file, StandardCharsets.UTF_8);
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            if (line.isEmpty() || (line.startsWith("#") && !line.startsWith("## "))) continue;
            if (line.startsWith("## ")) {
                current = new TestCase(line.substring(3).trim());
                cases.add(current);
                continue;
            }
            if (current == null) {
                current = new TestCase("(unnamed)");
                cases.add(current);
            }
            String call = line;
            String expected = null;
            if (line.endsWith(" ->")) {
                call = line.substring(0, line.length() - 3);
                expected = "";
            } else if (line.contains(" -> ")) {
                int at = line.indexOf(" -> ");
                call = line.substring(0, at);
                expected = line.substring(at + 4).trim();
            }
            String[] parts = call.trim().split("\\s+");
            String[] args = new String[parts.length - 1];
            System.arraycopy(parts, 1, args, 0, args.length);
            current.steps.add(new Step(i + 1, parts[0], args, expected, line));
        }
        return cases;
    }

    static String camel(String op) {
        StringBuilder out = new StringBuilder();
        boolean upper = false;
        for (char c : op.toCharArray()) {
            if (c == '_') {
                upper = true;
            } else {
                out.append(upper ? Character.toUpperCase(c) : c);
                upper = false;
            }
        }
        return out.toString();
    }

    static Method find(Class<?> cls, String name, int argCount) {
        for (Method m : cls.getMethods()) {
            if (m.getName().equals(name) && m.getParameterCount() == argCount) return m;
        }
        return null;
    }

    static Object convert(String arg, Class<?> type) {
        if (type == int.class || type == Integer.class) return Integer.parseInt(arg);
        if (type == long.class || type == Long.class) return Long.parseLong(arg);
        if (type == boolean.class || type == Boolean.class) return Boolean.parseBoolean(arg);
        return arg;
    }

    static String fmt(Object value) {
        if (value == null) return "null";
        return String.valueOf(value);
    }

    static String runCase(Class<?> cls, TestCase testCase) throws ReflectiveOperationException {
        Object subject = cls.getDeclaredConstructor().newInstance();
        for (Step step : testCase.steps) {
            String where = "line " + step.line + ": " + step.text;
            String name = camel(step.op);
            Method method = find(cls, name, step.args.length);
            if (method == null) {
                return where + "\n        method " + name + "() with " + step.args.length
                        + " arguments not found (not written yet?)";
            }
            Object[] args = new Object[step.args.length];
            Class<?>[] types = method.getParameterTypes();
            Object result;
            try {
                for (int i = 0; i < args.length; i++) args[i] = convert(step.args[i], types[i]);
                result = method.invoke(subject, args);
            } catch (InvocationTargetException e) {
                Throwable cause = e.getCause();
                StackTraceElement at = cause.getStackTrace().length > 0 ? cause.getStackTrace()[0] : null;
                return where + "\n        threw " + cause.getClass().getSimpleName() + ": " + cause.getMessage()
                        + (at == null ? "" : " (" + at.getFileName() + ":" + at.getLineNumber() + ")");
            } catch (NumberFormatException e) {
                return where + "\n        could not convert the arguments: " + e.getMessage();
            }
            if (step.expected != null && !fmt(result).equals(step.expected)) {
                return where + "\n        expected '" + step.expected + "', got '" + fmt(result) + "'";
            }
        }
        return null;
    }

    public static void main(String[] argv) throws Exception {
        Properties cfg = new Properties();
        try (Reader reader = Files.newBufferedReader(Path.of("harness.cfg"), StandardCharsets.UTF_8)) {
            cfg.load(reader);
        }
        Class<?> cls = Class.forName(cfg.getProperty("class"));
        List<Path> files = new ArrayList<>();
        try (DirectoryStream<Path> dir = Files.newDirectoryStream(Path.of("tests"), "level*.txt")) {
            for (Path p : dir) files.add(p);
        }
        files.sort(null);
        if (argv.length > 0) files.removeIf(p -> !p.getFileName().toString().equals("level" + argv[0] + ".txt"));
        int total = 0;
        int passedTotal = 0;
        for (Path file : files) {
            List<TestCase> cases = parse(file);
            int passed = 0;
            System.out.println(file.getFileName());
            for (TestCase testCase : cases) {
                String failure = runCase(cls, testCase);
                if (failure == null) {
                    passed++;
                    System.out.println("  PASS  " + testCase.name);
                } else {
                    System.out.println("  FAIL  " + testCase.name + "\n        " + failure);
                }
            }
            String stem = file.getFileName().toString().replace(".txt", "");
            System.out.println(stem + ": " + passed + "/" + cases.size() + " cases passed\n");
            total += cases.size();
            passedTotal += passed;
        }
        System.out.println("TOTAL: " + passedTotal + "/" + total + " cases passed");
        System.exit(passedTotal == total && total > 0 ? 0 : 1);
    }
}
