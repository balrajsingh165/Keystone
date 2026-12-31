fun start(scope: CoroutineScope) {
    // ruleid: kotlin-002-no-global-scope
    GlobalScope.launch { work() }
    // ok: kotlin-002-no-global-scope
    scope.launch { work() }
}
