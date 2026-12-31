using System.Linq;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

public class SearchController : Controller
{
    private readonly AppDb _db;

    public IActionResult Search(string term)
    {
        var rows = _db.Users.FromSqlRaw($"SELECT * FROM Users WHERE Name LIKE '%{term}%'").ToList();
        return Json(rows);
    }
}
