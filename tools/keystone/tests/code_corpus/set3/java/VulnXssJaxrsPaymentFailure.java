package internal.checkout.pages;

import javax.ws.rs.DefaultValue;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.QueryParam;
import javax.ws.rs.core.MediaType;
import javax.ws.rs.core.Response;

@Path("/checkout")
class PaymentResultResource {

    @GET
    @Path("/failed")
    public Response paymentFailed(@QueryParam("order") String orderRef,
                                  @QueryParam("reason") @DefaultValue("The payment was declined") String reason) {
        StringBuilder page = new StringBuilder("<!doctype html><html><body>");
        page.append("<h2>We could not complete your payment</h2>");
        page.append("<p class=\"reason\">").append(reason).append("</p>");
        page.append("<p>Order reference: ").append(orderRef).append("</p>");
        page.append("<a href=\"/checkout/retry\">Try again</a></body></html>");
        return Response.ok(page.toString())
                .type(MediaType.TEXT_HTML)
                .header("Cache-Control", "no-store")
                .build();
    }
}
