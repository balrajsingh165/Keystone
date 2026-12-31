using Dapper;
using Microsoft.Data.SqlClient;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
var connectionString = builder.Configuration.GetConnectionString("Orders");

app.MapGet("/orders", async (string customer, string? status) =>
{
    var sql = "SELECT Id, Total, Status FROM Orders WHERE Customer = @customer";
    if (!string.IsNullOrEmpty(status))
    {
        sql += " AND Status = @status";
    }
    await using var connection = new SqlConnection(connectionString);
    var orders = await connection.QueryAsync(sql, new { customer, status });
    return Results.Ok(orders);
});

app.Run();
