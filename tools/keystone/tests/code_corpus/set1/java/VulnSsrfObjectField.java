package app;

import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import javax.servlet.http.HttpServletRequest;

public class VulnSsrfObjectField {
    private String callbackUrl;

    public void configure(HttpServletRequest request) {
        this.callbackUrl = request.getParameter("callback");
    }

    public byte[] fire() throws IOException {
        URL url = new URL(this.callbackUrl);
        try (InputStream in = url.openStream()) {
            return in.readAllBytes();
        }
    }
}
