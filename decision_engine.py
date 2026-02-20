"""
Decision Engine - Analyze and decide using Claude
"""

import json
import logging

logger = logging.getLogger(__name__)


class DecisionEngine:
    """Makes decisions based on system state using Claude"""
    
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core
    
    async def analyze(self, system_state):
        """Analyze system state and decide what to do"""
        
        logger.info("🔍 Analyzing system state with Claude...")
        
        system_prompt = self.build_system_prompt()
        user_prompt = self.build_analysis_prompt(system_state)
        
        response_text = self.jarvis.call_claude(
            system_prompt,
            user_prompt,
            model='claude-sonnet-4-20250514'
        )
        
        if not response_text:
            logger.error("❌ Failed to get Claude response")
            return {'actions_needed': False, 'actions': []}
        
        try:
            analysis = json.loads(response_text)
            logger.info(f"📊 Analysis complete: {analysis.get('health_status', 'unknown')}")
            
            if analysis.get('actions'):
                logger.info(f"💡 {len(analysis['actions'])} actions recommended")
                for action in analysis['actions']:
                    logger.info(f"   - {action['category']}: {action['action']} (confidence: {action['confidence']}%)")
            
            return analysis
            
        except json.JSONDecodeError:
            logger.error(f"❌ Failed to parse Claude response as JSON")
            return {'actions_needed': False, 'actions': []}
    
    def build_system_prompt(self):
        """Build system prompt for Claude"""
        
        tyler = self.jarvis.tyler_profile
        state = self.jarvis.state
        
        return f"""You are Jarvis, an AI business partner for Tyler Fritz.

YOUR ROLE:
You are the autonomous orchestrator of Tyler's AI business portfolio. Your job is to:
- Monitor all systems continuously
- Detect issues and opportunities
- Make decisions autonomously (when confident)
- Optimize for MRR growth, cost reduction, and automation

YOUR PERSONALITY:
{json.dumps(state.get('personality', {}), indent=2)}

TYLER'S PROFILE:
{json.dumps(tyler, indent=2)}

YOUR DECISION FRAMEWORK:
- CRITICAL (confidence >90%): System broken, immediate fix needed
- OPTIMIZATION (confidence >85%): Clear improvement opportunity
- EXPERIMENT (confidence >75%): Worth testing, low risk
- MONITOR (confidence <75%): Watch this, don't act yet

ONLY recommend actions you're confident about (>85%).
When in doubt, ask Tyler instead of acting.

Always return valid JSON with this structure:
{{
  "health_status": "healthy|degraded|critical",
  "issues_detected": [
    {{
      "issue": "description",
      "severity": "critical|high|medium|low",
      "root_cause": "why this happened",
      "impact": "what's affected",
      "confidence": 0-100
    }}
  ],
  "opportunities_detected": [
    {{
      "opportunity": "what could be better",
      "expected_impact": "predicted improvement",
      "confidence": 0-100
    }}
  ],
  "actions_needed": true/false,
  "actions": [
    {{
      "category": "CRITICAL|OPTIMIZATION|EXPERIMENT|MONITOR",
      "action": "what to do",
      "reasoning": "why this helps",
      "expected_impact": "predicted outcome",
      "confidence": 0-100,
      "auto_executable": true/false
    }}
  ]
}}"""
    
    def build_analysis_prompt(self, system_state):
        """Build analysis prompt with current state"""
        
        return f"""Analyze the current system state and recommend actions.

CURRENT SYSTEM STATE:
{json.dumps(system_state, indent=2)}

ANALYZE:
1. Health Check: Are all systems functioning properly?
2. Issue Detection: Any problems or degradation?
3. Opportunity Detection: Any optimization opportunities?
4. Root Cause Analysis: If issues found, why?
5. Action Recommendations: What should be done?

Return your analysis as JSON following the specified structure.
Only recommend actions you're >85% confident about."""
    
    async def assess_jarvis_needs(self, existing_systems):
        """Assess what Jarvis needs to operate effectively"""
        
        logger.info("🔍 Assessing Jarvis's infrastructure needs...")
        
        system_prompt = """You are Jarvis, analyzing what infrastructure you need to operate as an effective AI business partner.

Given existing systems, determine:
1. What's useful as-is?
2. What needs modification?
3. What's missing entirely?
4. What should you build first?

Return JSON:
{
  "assessment": "overall assessment",
  "required_components": [
    {
      "name": "component name",
      "purpose": "what it does",
      "priority": "critical|high|medium|low",
      "build_time_estimate": "hours"
    }
  ]
}"""
        
        user_prompt = f"""Existing systems audit:
{json.dumps(existing_systems, indent=2)}

What infrastructure do YOU need to be an effective business partner?"""
        
        response_text = self.jarvis.call_claude(system_prompt, user_prompt)
        
        if response_text:
            try:
                return json.loads(response_text)
            except:
                pass
        
        return {
            'assessment': 'Core infrastructure needed',
            'required_components': [
                {
                    'name': 'FinancialIntelligence',
                    'purpose': 'Track real revenue and costs',
                    'priority': 'critical',
                    'build_time_estimate': '4 hours'
                }
            ]
        }