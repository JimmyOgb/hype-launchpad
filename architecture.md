# Architecture — HypeLaunchpad

## Storage: Single TreeMap Pattern

GenLayer only supports one TreeMap initialization per contract. All state
uses prefixed string keys:

  "owner"        -> contract deployer address
  "count"        -> total launch campaigns created
  "launch:1"     -> JSON record for launch campaign 1
  "launch:2"     -> JSON record for launch campaign 2

## Why the Original Constructor-Args Design Fails

The original concept used:

  def __init__(self, url: str, criteria: str):
      self.target_url = url
      ...

GenLayer contract constructors are not designed to take launch-specific
parameters at deploy time -- a launchpad needs to support MANY tokens
over its lifetime, not just one hardcoded at deployment. This version
moves campaign creation into a write method, create_launch(), so the
single deployed contract can host unlimited launch campaigns.

## Execution Flow

evaluate_launch_readiness(launch_id) called
  |
  +-- Load launch record, check is_launched (early return if true)
  +-- Capture locals (url, criteria) before nondet closure
  |
  +-- def run_evaluation() -> typing.Any:
          gl.nondet.web.render(url, mode="text")[:3000]
          gl.nondet.exec_prompt(prompt)
          return json.loads(result)   <- parsed dict, not string
  |
  +-- gl.eq_principle.strict_eq(run_evaluation)
      All 5 nodes must return identical {decision, reason}
  |
  +-- if decision == "APPROVE":
          is_launched = True, status = "LAUNCHED"
      else:
          status stays "PENDING_CRITERIA" (re-evaluatable later)

## Why Re-Evaluation Is Allowed on Rejection

Unlike a one-shot gate, rejected campaigns are NOT marked as permanently
failed. status remains "PENDING_CRITERIA", meaning anyone can call
evaluate_launch_readiness() again later once more organic evidence
(commits, forum threads) has accumulated. Only an APPROVE decision sets
is_launched = True, which is checked at the top of the method to prevent
re-launching an already-launched token.

## Type Constraints

  Class annotations : TreeMap[str, str] only
  Method parameters  : str, u256, bool        (NOT float, dict)
  Write returns      : typing.Any
  View returns        : str                    (NOT dict, list, bool-as-status)

## Fixed API Calls

  gl.execute_web_request(url)              -> gl.nondet.web.render(url, mode="text")
  gl.nondet.llm.call(prompt=, model=)       -> gl.nondet.exec_prompt(prompt)
  gl.json.loads(...)                        -> json.loads(...)  (plain stdlib import)
