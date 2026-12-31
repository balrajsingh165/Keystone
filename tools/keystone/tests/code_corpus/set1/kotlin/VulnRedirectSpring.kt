package app

import javax.servlet.http.HttpServletResponse
import org.springframework.stereotype.Controller
import org.springframework.web.bind.annotation.*

@Controller
class VulnRedirectSpring {
    @GetMapping("/login/done")
    fun done(@RequestParam next: String, response: HttpServletResponse) {
        response.sendRedirect(next)
    }
}
