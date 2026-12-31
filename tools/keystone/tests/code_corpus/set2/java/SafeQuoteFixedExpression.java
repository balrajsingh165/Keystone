package com.checkout.web;

import java.util.Map;
import org.springframework.expression.Expression;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.expression.spel.support.StandardEvaluationContext;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
class QuoteController {
    private static final Expression TOTAL =
            new SpelExpressionParser().parseExpression("#price * #quantity * (1 - #discount)");

    @GetMapping("/quotes/total")
    public Map<String, Object> total(@RequestParam double price,
                                     @RequestParam int quantity,
                                     @RequestParam(defaultValue = "0") double discount,
                                     @RequestParam(defaultValue = "") String label) {
        StandardEvaluationContext context = new StandardEvaluationContext();
        context.setVariable("price", price);
        context.setVariable("quantity", quantity);
        context.setVariable("discount", discount);
        return Map.of("label", label, "total", TOTAL.getValue(context, Double.class));
    }
}
