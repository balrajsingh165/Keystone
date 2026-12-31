package app;

import java.io.IOException;

public class SafeConstantCommand {
    public String head() throws IOException {
        Process process = new ProcessBuilder("git", "rev-parse", "HEAD").start();
        return new String(process.getInputStream().readAllBytes()).trim();
    }

    public void uptime() throws IOException {
        Runtime.getRuntime().exec("uptime");
    }
}
