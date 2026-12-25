package com.example.shared.http;

import java.time.Duration;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * The shared way to build outbound HTTP clients. Every client it builds has explicit
 * connect and read timeouts and starts from the Spring-configured RestClient.Builder.
 */
@Component
public class HttpClientFactory {

    private final RestClient.Builder builder;

    public HttpClientFactory(RestClient.Builder builder) {
        this.builder = builder;
    }

    /** Builds a client for one upstream base URL with the given timeouts. */
    public RestClient create(String baseUrl, Duration connectTimeout, Duration readTimeout) {
        SimpleClientHttpRequestFactory requestFactory = new SimpleClientHttpRequestFactory();
        requestFactory.setConnectTimeout(connectTimeout);
        requestFactory.setReadTimeout(readTimeout);
        return builder.clone()
                .baseUrl(baseUrl)
                .requestFactory(requestFactory)
                .build();
    }
}
