package com.example.shared.validation;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** Shared postal-address checks. Returns error codes rather than throwing. */
public final class AddressValidator {

    private static final Pattern PIN_CODE = Pattern.compile("^[1-9]\\d{5}$");
    private static final int MAX_LINE = 120;
    private static final int MAX_CITY = 60;

    private AddressValidator() {
    }

    /** Returns an empty list when the address is valid, otherwise one code per problem. */
    public static List<String> validate(String line1, String line2, String city, String pinCode) {
        List<String> errors = new ArrayList<>();
        if (isBlank(line1) || line1.length() > MAX_LINE) {
            errors.add("ADDRESS_LINE1_INVALID");
        }
        if (line2 != null && line2.length() > MAX_LINE) {
            errors.add("ADDRESS_LINE2_INVALID");
        }
        if (isBlank(city) || city.length() > MAX_CITY) {
            errors.add("CITY_INVALID");
        }
        if (pinCode == null || !PIN_CODE.matcher(pinCode).matches()) {
            errors.add("PIN_CODE_INVALID");
        }
        return errors;
    }

    public static boolean isValid(String line1, String line2, String city, String pinCode) {
        return validate(line1, line2, city, pinCode).isEmpty();
    }

    private static boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
