package com.checkout.web;

import java.util.Map;
import org.springframework.expression.ExpressionParser;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.expression.spel.support.StandardEvaluationContext;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
class DiscountController {
    private final ExpressionParser parser = new SpelExpressionParser();

    @PostMapping("/discounts/evaluate")
    public Map<String, Object> evaluate(@RequestBody Map<String, String> body) {
        String rule = body.get("rule");
        StandardEvaluationContext context = new StandardEvaluationContext();
        context.setVariable("total", Double.parseDouble(body.getOrDefault("total", "0")));
        Object result = parser.parseExpression(rule).getValue(context);
        return Map.of("rule", rule, "result", String.valueOf(result));
    }
}
