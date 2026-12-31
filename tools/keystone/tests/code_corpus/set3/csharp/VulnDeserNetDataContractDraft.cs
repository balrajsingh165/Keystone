using System.Net;
using System.Net.Http;
using System.Runtime.Serialization;
using System.Threading.Tasks;
using System.Web.Http;

namespace Quoting.Service.Controllers
{
    [RoutePrefix("api/quotes/drafts")]
    public class QuoteDraftController : ApiController
    {
        private readonly IQuoteDraftStore _drafts;

        public QuoteDraftController(IQuoteDraftStore drafts)
        {
            _drafts = drafts;
        }

        [HttpPost, Route("restore")]
        public async Task<HttpResponseMessage> Restore()
        {
            using (var payload = await Request.Content.ReadAsStreamAsync())
            {
                var serializer = new NetDataContractSerializer();
                var draft = (QuoteDraft)serializer.Deserialize(payload);
                _drafts.Save(User.Identity.Name, draft);
                return Request.CreateResponse(HttpStatusCode.OK, new { draft.QuoteNumber, lines = draft.Lines.Count });
            }
        }
    }
}
