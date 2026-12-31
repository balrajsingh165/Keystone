/** Starts the customer service. */
package com.example

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication

/** Spring Boot entry point for the customer service. */
@SpringBootApplication
class Application

/** Runs the service. */
fun main(args: Array<String>) {
    runApplication<Application>(*args)
}
