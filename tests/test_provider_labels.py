"""Labels checked against wording from companies' own public status feeds."""
import unittest
from blast.matching import evidence

INFERRED="attribution names only the model; provider identity inferred"

def label(title,body):
    return {m["provider_id"]:(m["cause_status"],m["confidence"]) for m in evidence(body,title)}

class BlameSplitAcrossSentences(unittest.TestCase):
    def test_company_healthy_while_provider_models_fail(self):
        found=label("Voice Agent Elevated Error Rate with Deepgram-Managed OpenAI Models","We are currently observing elevated error rates for customers using Deepgram-managed OpenAI models with Voice Agent API. As a workaround, we recommend switching to a different think provider or adding a non-OpenAI fallback. Deepgram infrastructure remains healthy.")
        self.assertEqual(found["openai"],("provider_attributed","explicit attribution"))

    def test_third_party_named_only_in_title(self):
        found=label("Voice Agent third-party provider instability (Google)","We are currently observing failures affecting requests to the default Deepgram managed Google models in Voice Agent. The requests processed through gemini-enterprise-agent models are not impacted. We are actively working towards a solution with our downstream provider.")
        self.assertEqual(found["google"],("provider_attributed","explicit attribution"))

    def test_waiting_for_provider_to_confirm(self):
        found=label("Increased error rates on Anthropic models","We are watching the system recover, and are waiting for Anthropic to confirm mitigation. We are currently investigating an issue involving Anthropic models.")
        self.assertEqual(found["anthropic"],("provider_attributed","explicit attribution"))

    def test_model_name_with_unnamed_provider_is_marked_inferred(self):
        runway=label("Elevated Gemini Omni Flash failures","We're seeing elevated failures and delays for video generations that use Gemini Omni Flash models. We're working with our upstream provider to resolve it. Other video models are not affected.")
        self.assertEqual(runway["google"],("provider_attributed",INFERRED))
        github=label("Degraded availability for GPT-6 Luna in Copilot","GitHub Copilot requests using the GPT-6 Luna model experienced degraded availability. The degradation was caused by an issue with an upstream model provider.")
        self.assertEqual(github["openai"],("provider_attributed",INFERRED))

    def test_model_only_blame_in_one_sentence_is_also_inferred(self):
        found=label("Elevated errors on GPT-5.4 Nano","This was due to elevated errors with GPT-5.4 nano, a utility model. The elevated errors originated from an issue with an upstream model provider.")
        self.assertEqual(found["openai"],("provider_attributed",INFERRED))

class NotTheProvidersFault(unittest.TestCase):
    def assertNotBlamed(self,title,body):
        for pid,(cause,_) in label(title,body).items():self.assertNotEqual(cause,"provider_attributed",pid)

    def test_no_cause_given(self):
        self.assertNotBlamed("Gemini model inference requests are failing","We are observing intermittent failures for requests to Gemini models. The team has identified the root cause and is currently working on mitigation.")
        self.assertNotBlamed("GPT Image generations partially failing","Some GPT Image generations are failing. We have identified the cause and are deploying a fix.")

    def test_integration_or_customer_mentions(self):
        self.assertNotBlamed("Claude MCP connection not working","The connection fails for some users. We are working with our upstream provider.")
        self.assertNotBlamed("Codex integration sessions failing to start","The connection between Linear and OpenAI was failing and has now been rectified.")
        self.assertNotBlamed("Brex card payment declines at OpenAI","Some card payments at OpenAI were declined. Our upstream provider has resolved the issue.")

    def test_provider_is_only_the_workaround(self):
        self.assertNotBlamed("AI replies failing","Our upstream model provider has an outage. Switch to Claude until it is resolved.")

    def test_own_fault_wins(self):
        self.assertNotBlamed("Elevated errors on Gemini models","Requests to Gemini models failed. This was caused by our deploy, not our upstream provider.")

    def test_denied_external_cause(self):
        self.assertNotBlamed("Elevated errors on Gemini models","Requests to Gemini models failed. This is not related to our upstream provider.")

    def test_all_clear_is_not_blame(self):
        self.assertNotBlamed("Elevated errors on OpenAI models","Requests to OpenAI models returned errors. All systems are now operational.")

if __name__=="__main__":unittest.main()
