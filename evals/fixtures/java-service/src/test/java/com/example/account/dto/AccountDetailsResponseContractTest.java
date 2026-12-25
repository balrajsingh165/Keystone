package com.example.account.dto;

import static org.assertj.core.api.Assertions.assertThat;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;

/** Guards the published JSON shape of AccountDetailsResponse (openapi/accounts-api.yaml). */
class AccountDetailsResponseContractTest {

    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void serialisesEveryPublishedFieldWithItsPublishedType() throws Exception {
        AccountDetailsResponse response =
                new AccountDetailsResponse(1L, "XXXXXXXX0001", "SAV", "ACTIVE", "30-11-2026");

        JsonNode json = mapper.readTree(mapper.writeValueAsString(response));

        assertThat(json.get("accountId").isIntegralNumber()).isTrue();
        assertThat(json.get("maskedAccountNumber").asText()).isEqualTo("XXXXXXXX0001");
        assertThat(json.get("acctTyp").asText()).isEqualTo("SAV");
        assertThat(json.get("status").asText()).isEqualTo("ACTIVE");
        assertThat(json.get("lastStatementDate").isTextual()).isTrue();
        assertThat(json.get("lastStatementDate").asText()).isEqualTo("30-11-2026");
    }
}
