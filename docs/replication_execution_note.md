# December 0.5B replication: provider availability

The matched run stopped after saving 97 responses. The next planned request
was self-review for public-sum-00 in JSON mode. Ollama returned HTTP 500.
The original runner was resumed with the exact same request and reported
the provider message "prediction aborted, token repeat limit reached".
Neither attempt produced a completed response. No completed response was retried.

Before continuing the remaining requests, the following accounting rules were
fixed. Retain all completed responses and validate their original hashes.
Record the repeated-token provider failure as an unavailable response for that
planned slot. Continue the remaining requests without changing prompts, branch
order, model, format, seed, or token budget. Record further identical provider
failures separately without retrying them. If such a failure blocks an initial
response, mark its dependent branches as skipped. Stop for other operational errors.

The main table reports counts of correct results per 24 planned tasks and gives
the number of unavailable or skipped slots alongside the result. These are
end-to-end yields, not correctness rates conditional on getting a response.
Unavailable responses have no content score. This amendment follows observation
of a provider failure. It does not change the definition of a correct report
or retroactively amend the original pilot or November results.
