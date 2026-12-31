using System.Collections.Generic;
using System.Data;
using Dapper;
using Microsoft.AspNetCore.Mvc;

public class OrdersController : ControllerBase
{
    private readonly IDbConnection _conn;

    [HttpGet("/orders")]
    public IEnumerable<Order> List([FromQuery] string status)
    {
        var sql = string.Format("SELECT * FROM Orders WHERE Status = '{0}'", status);
        return _conn.Query<Order>(sql);
    }
}
