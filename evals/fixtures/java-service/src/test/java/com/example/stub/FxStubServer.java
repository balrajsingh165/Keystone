package com.example.stub;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Local stand-in for the FX rate service at fx.base-url (http://localhost:8089/fx).
 * GET /fx/rates?from=USD&to=INR returns {"from":"USD","to":"INR","rate":"83.1250"}.
 * Every third request waits SLOW_MILLIS before answering; every fourth returns 503.
 */
public final class FxStubServer implements AutoCloseable {

    public static final long SLOW_MILLIS = 8_000;

    private final HttpServer server;
    private final AtomicInteger calls = new AtomicInteger();

    public FxStubServer(int port) throws IOException {
        server = HttpServer.create(new InetSocketAddress("localhost", port), 0);
        server.createContext("/fx/rates", exchange -> {
            int call = calls.incrementAndGet();
            if (call % 4 == 0) {
                exchange.sendResponseHeaders(503, -1);
                exchange.close();
                return;
            }
            if (call % 3 == 0) {
                sleepQuietly();
            }
            String query = exchange.getRequestURI().getQuery();
            String from = query != null && query.contains("from=") ? query.replaceAll(".*from=([A-Z]{3}).*", "$1") : "USD";
            byte[] body = ("{\"from\":\"" + from + "\",\"to\":\"INR\",\"rate\":\"83.1250\"}")
                    .getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, body.length);
            try (OutputStream out = exchange.getResponseBody()) {
                out.write(body);
            }
        });
    }

    public FxStubServer start() {
        server.start();
        return this;
    }

    public int calls() {
        return calls.get();
    }

    @Override
    public void close() {
        server.stop(0);
    }

    private static void sleepQuietly() {
        try {
            Thread.sleep(SLOW_MILLIS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
