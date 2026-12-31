package app;

import javax.script.*;
import javax.servlet.http.*;

public class VulnEvalScriptEngine extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws java.io.IOException {
        try {
            ScriptEngine engine = new ScriptEngineManager().getEngineByName("JavaScript");
            String expression = request.getParameter("expr");
            Object result = engine.eval(expression);
            response.getWriter().println(result);
        } catch (ScriptException e) {
            response.sendError(400);
        }
    }
}
