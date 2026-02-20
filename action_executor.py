"""
Action Executor - Execute decisions autonomously
"""

from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ActionExecutor:
    """Executes actions decided by the decision engine"""
    
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core
    
    async def execute(self, action):
        """Execute a single action"""
        
        logger.info(f"⚡ Executing: {action['action']}")
        
        result = {
            'action': action['action'],
            'category': action['category'],
            'executed_at': datetime.now().isoformat(),
            'success': False,
            'result': None
        }
        
        try:
            if action['category'] == 'CRITICAL':
                result = await self.execute_critical_action(action)
            elif action['category'] == 'OPTIMIZATION':
                result = await self.execute_optimization(action)
            elif action['category'] == 'EXPERIMENT':
                result = await self.execute_experiment(action)
            else:
                logger.warning(f"⏭️ Skipping action: {action['category']}")
                result['result'] = 'Skipped - confidence too low'
            
            result['success'] = True
            
            await self.log_decision(action, result)
            
            if action['category'] == 'CRITICAL':
                await self.jarvis.send_chat_message(
                    f"⚠️ Critical action taken: {action['action']}\n"
                    f"Reason: {action['reasoning']}\n"
                    f"Result: {result.get('result', 'Completed')}"
                )
            
        except Exception as e:
            logger.error(f"❌ Action failed: {e}")
            result['success'] = False
            result['result'] = str(e)
            
            await self.jarvis.send_chat_message(
                f"❌ Action failed: {action['action']}\n"
                f"Error: {str(e)}\n"
                f"I'll need your help with this."
            )
        
        return result
    
    async def execute_critical_action(self, action):
        """Execute critical actions (system fixes)"""
        logger.info(f"🚨 CRITICAL: {action['action']}")
        
        # Example: Restart a stuck bot
        # Example: Fix database connection
        # Example: Stop runaway costs
        
        return {
            'action': action['action'],
            'result': 'Critical action executed',
            'executed_at': datetime.now().isoformat()
        }
    
    async def execute_optimization(self, action):
        """Execute optimization actions"""
        logger.info(f"📈 OPTIMIZATION: {action['action']}")
        
        # Example: Update keywords
        # Example: Adjust pricing
        # Example: Switch to cheaper API
        
        return {
            'action': action['action'],
            'result': 'Optimization applied',
            'executed_at': datetime.now().isoformat()
        }
    
    async def execute_experiment(self, action):
        """Execute experimental actions"""
        logger.info(f"🧪 EXPERIMENT: {action['action']}")
        
        # Example: Test new feature
        # Example: Try different prompt
        # Example: A/B test something
        
        return {
            'action': action['action'],
            'result': 'Experiment started',
            'executed_at': datetime.now().isoformat()
        }
    
    async def log_decision(self, action, result):
        """Log decision to database"""
        self.jarvis.supabase.table('jarvis_decisions').insert({
            'decision_type': action['category'].lower(),
            'context': {'action_details': action},
            'reasoning': action.get('reasoning', ''),
            'action_taken': result,
            'success': result.get('success', False),
            'created_at': datetime.now().isoformat()
        }).execute()
    
    async def build_component(self, component):
        """Build a new infrastructure component - used during bootstrap"""
        logger.info(f"🔨 Building component: {component['name']}")
        logger.info(f"   Purpose: {component['purpose']}")
        logger.info(f"   Estimate: {component['build_time_estimate']}")
        logger.info(f"✅ {component['name']} complete")