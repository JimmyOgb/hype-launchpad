# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *

import json
import typing


class HypeLaunchpad(gl.Contract):
    # Single TreeMap — keys are prefixed strings:
    #   "owner"            -> contract owner address
    #   "count"            -> total launch campaigns created (str int)
    #   "launch:{id}"      -> JSON launch campaign record
    state: TreeMap[str, str]

    def __init__(self):
        self.state = TreeMap()
        self.state["owner"] = str(gl.message.sender_address)
        self.state["count"] = "0"

    # ── helpers ────────────────────────────────────────────────────────

    def _count(self) -> int:
        return int(self.state["count"])

    def _launch_key(self, launch_id: int) -> str:
        return "launch:" + str(launch_id)

    def _get_launch(self, launch_id: int) -> dict:
        k = self._launch_key(launch_id)
        if k not in self.state:
            raise Exception("Launch campaign does not exist.")
        return json.loads(self.state[k])

    def _save_launch(self, launch_id: int, launch: dict) -> None:
        self.state[self._launch_key(launch_id)] = json.dumps(launch)

    # ── write methods ──────────────────────────────────────────────────

    @gl.public.write
    def create_launch(
        self,
        token_name: str,
        target_url: str,
        criteria_prompt: str,
    ) -> typing.Any:
        """
        Creator deploys a new token launch campaign with a plain-English
        readiness criteria. The bonding curve / liquidity unlock is gated
        until evaluate_launch_readiness() confirms AI consensus approval.

        Args:
            token_name:       Name or ticker of the token being launched.
            target_url:       URL to scrape for proof of organic hype
                              (community forum, GitHub repo, etc).
            criteria_prompt:  Plain English description of what counts as
                              genuine engagement (e.g. "must have 3+ positive
                              developer threads and 5+ GitHub commits").

        Returns:
            The new launch campaign's integer ID.
        """
        new_count = self._count() + 1
        launch_id = new_count
        creator   = str(gl.message.sender_address)

        launch = {
            "id":               launch_id,
            "token_name":       token_name,
            "creator":          creator,
            "target_url":       target_url,
            "criteria_prompt":  criteria_prompt,
            "status":           "PENDING_CRITERIA",
            "review_summary":   "",
            "is_launched":      False,
        }

        self._save_launch(launch_id, launch)
        self.state["count"] = str(new_count)

        return launch_id

    @gl.public.write
    def evaluate_launch_readiness(self, launch_id: u256) -> typing.Any:
        """
        Triggers AI consensus evaluation of whether the token's organic
        hype/engagement meets its creator-defined criteria. Five validator
        nodes independently fetch the target URL and judge it against the
        plain-English criteria. Only on full agreement does the liquidity
        unlock get approved.

        Args:
            launch_id: The launch campaign to evaluate.

        Returns:
            "Launch Approved!" or "Launch Rejected: ..." with reasoning.
        """
        lid    = int(launch_id)
        launch = self._get_launch(lid)

        if launch["is_launched"]:
            return "Already launched!"

        url      = launch["target_url"]
        criteria = launch["criteria_prompt"]

        def run_evaluation() -> typing.Any:
            try:
                web_data = gl.nondet.web.render(url, mode="text")[:3000]
            except Exception:
                web_data = "Source unavailable."

            prompt = f"""
You are a decentralized project validator for a token launchpad.
Evaluate the provided web data against the creator's launch criteria.
Your goal is to filter out sybil bot clusters and empty shell projects,
approving only genuine organic engagement.

Launch Criteria:
{criteria}

Scraped Web Data:
{web_data}

Respond with the following JSON format:
{{
    "decision": str,  // "APPROVE" or "REJECT"
    "reason": str     // one or two sentence explanation
}}
It is mandatory that you respond only using the JSON format above,
nothing else. Don't include any other words or characters,
your output must be only JSON without any formatting prefix or suffix.
This result should be perfectly parsable by a JSON parser without errors.
"""
            result = (
                gl.nondet.exec_prompt(prompt)
                .replace("```json", "")
                .replace("```", "")
            )
            print(result)
            return json.loads(result)

        verdict = gl.eq_principle.strict_eq(run_evaluation)

        decision = verdict.get("decision", "REJECT")
        reason   = verdict.get("reason", "No reason provided.")

        launch["review_summary"] = reason

        if decision == "APPROVE":
            launch["status"]      = "LAUNCHED"
            launch["is_launched"] = True
            self._save_launch(lid, launch)
            return "Launch Approved! " + reason
        else:
            launch["status"] = "PENDING_CRITERIA"
            self._save_launch(lid, launch)
            return "Launch Rejected: " + reason

    # ── view methods ───────────────────────────────────────────────────

    @gl.public.view
    def get_status(self, launch_id: u256) -> str:
        """Returns a human-readable status summary for a launch campaign."""
        lid = int(launch_id)
        if self._launch_key(lid) not in self.state:
            return "Launch campaign not found."
        launch = self._get_launch(lid)
        return (
            "Status: " + launch["status"]
            + " | Token: " + launch["token_name"]
            + " | Last Review: " + (launch["review_summary"] or "No review yet.")
        )

    @gl.public.view
    def get_launch(self, launch_id: u256) -> str:
        """Returns the full launch campaign record as a JSON string."""
        lid = int(launch_id)
        k = self._launch_key(lid)
        if k not in self.state:
            return '{"error": "Launch campaign not found."}'
        return self.state[k]

    @gl.public.view
    def get_total_launches(self) -> str:
        """Returns the total number of launch campaigns created."""
        return self.state["count"]

    @gl.public.view
    def get_owner(self) -> str:
        """Returns the contract owner address."""
        return self.state["owner"]
