package app

import java.io.InputStream
import java.io.ObjectInputFilter
import java.io.ObjectInputStream

fun readOrder(stream: InputStream): Any {
    val input = ObjectInputStream(stream)
    input.setObjectInputFilter(ObjectInputFilter.Config.createFilter("app.dto.*;!*"))
    return input.readObject()
}
