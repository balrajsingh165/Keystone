package app

import android.app.Activity
import android.database.sqlite.SQLiteDatabase
import android.os.Bundle

class VulnSqliAndroidRawQuery : Activity() {
    private lateinit var db: SQLiteDatabase

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val term = intent.getStringExtra("q")
        val cursor = db.rawQuery("SELECT * FROM notes WHERE title LIKE '%" + term + "%'", null)
        cursor.close()
    }
}
