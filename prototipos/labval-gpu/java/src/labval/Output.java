package labval;

import java.io.BufferedWriter;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/** Shared formats (README.md, Formats): dump (one number per line, Double.toString), per-pass dump
 *  (pass_01.txt …) and "key=value" timing lines on stderr. */
final class Output {
    static void dump(Path f, double[] val, double[] pp) {
        try (BufferedWriter w = Files.newBufferedWriter(f, StandardCharsets.UTF_8)) {
            for (double x : val) { w.write(Double.toString(x)); w.write('\n'); }
            if (pp != null) for (double x : pp) { w.write(Double.toString(x)); w.write('\n'); }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static PerPass dumpPerPass(Path dir) {
        try {
            Files.createDirectories(dir);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        return (k, val, pp) -> dump(dir.resolve(String.format("pass_%02d.txt", k)), val, pp);
    }

    /** timing("side", "java", "mode", "gs", …) prints "side=java mode=gs …" on stderr. */
    static void timing(String... keyValue) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i + 1 < keyValue.length; i += 2) {
            if (s.length() > 0) s.append(' ');
            s.append(keyValue[i]).append('=').append(keyValue[i + 1]);
        }
        System.err.println(s);
    }
}
