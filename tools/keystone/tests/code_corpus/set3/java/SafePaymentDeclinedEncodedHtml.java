package internal.checkout.pages;

import javax.ws.rs.DefaultValue;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.QueryParam;
import javax.ws.rs.core.MediaType;
import javax.ws.rs.core.Response;
import org.owasp.encoder.Encode;

@Path("/checkout")
class PaymentDeclinedResource {

    @GET
    @Path("/declined")
    public Response paymentDeclined(@QueryParam("order") String orderRef,
                                    @QueryParam("reason") @DefaultValue("The payment was declined") String reason) {
        String page = "<!doctype html><html><body>"
                + "<h2>We could not complete your payment</h2>"
                + "<p class=\"reason\">" + Encode.forHtml(reason) + "</p>"
                + "<p>Order reference: " + Encode.forHtml(orderRef) + "</p>"
                + "<a href=\"/checkout/retry\">Try again</a></body></html>";
        return Response.ok(page).type(MediaType.TEXT_HTML).header("Cache-Control", "no-store").build();
    }
}
