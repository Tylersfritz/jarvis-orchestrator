"""
Memory System - Learn from outcomes
"""

from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MemorySystem:
    """Stores and retrieves memories, learns from outcomes"""
    
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core
    
    async def store_heartbeat(self, system_state, analysis, actions_taken):
        """Store heartbeat in memory"""
        # Already logged in jarvis_core.log_heartbeat
        pass
    
    async def learn_from_outcome(self, decision, outcome):
        """Learn from a decision outcome"""
        
        if outcome['success']:
            lesson = f"Action '{decision['action']}' succeeded. {outcome.get('result', '')}"
        else:
            lesson = f"Action '{decision['action']}' failed. Avoid similar actions. Error: {outcome.get('result', '')}"
        
        # Store lesson
        self.jarvis.supabase.table('jarvis_decisions').update({
            'outcome': outcome,
            'lessons_learned': lesson
        }).eq('id', decision.get('id')).execute()
        
        logger.info(f"📚 Learned: {lesson[:100]}...")