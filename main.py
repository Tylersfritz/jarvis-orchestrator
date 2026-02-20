"""
Jarvis Orchestrator - Main Entry Point
Runs 24/7 heartbeat loop, monitors systems, makes decisions
"""

import asyncio
import os
import sys
from datetime import datetime, timedelta
from jarvis_core import JarvisCore
from system_monitor import SystemMonitor
from decision_engine import DecisionEngine
from action_executor import ActionExecutor
from memory_system import MemorySystem
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class JarvisOrchestrator:
    """
    Main orchestrator - runs heartbeat loop continuously
    """
    
    def __init__(self):
        self.jarvis = JarvisCore()
        self.monitor = SystemMonitor(self.jarvis)
        self.decision_engine = DecisionEngine(self.jarvis)
        self.executor = ActionExecutor(self.jarvis)
        self.memory = MemorySystem(self.jarvis)
        
        self.heartbeat_interval = 600  # 10 minutes in seconds
        self.running = True
        
    async def start(self):
        """Start the orchestrator"""
        logger.info("🤖 Jarvis Orchestrator starting...")
        
        # Initialize Jarvis
        await self.jarvis.initialize()
        
        # Bootstrap check - does Jarvis need to build infrastructure?
        if await self.jarvis.needs_bootstrap():
            logger.info("🏗️ Jarvis needs to bootstrap himself...")
            await self.bootstrap_jarvis()
        
        logger.info("✅ Jarvis fully operational. Starting heartbeat loop...")
        
        # Main heartbeat loop
        while self.running:
            try:
                await self.heartbeat_cycle()
                await asyncio.sleep(self.heartbeat_interval)
            except Exception as e:
                logger.error(f"❌ Heartbeat error: {e}", exc_info=True)
                await asyncio.sleep(60)
    
    async def heartbeat_cycle(self):
        """Main heartbeat - runs every 10 minutes"""
        
        heartbeat_start = datetime.now()
        logger.info(f"\n{'='*70}")
        logger.info(f"💓 HEARTBEAT #{await self.jarvis.get_heartbeat_count() + 1}")
        logger.info(f"{'='*70}\n")
        
        # STEP 1: Gather system state
        logger.info("📊 Gathering system state...")
        system_state = await self.monitor.gather_full_state()
        
        # STEP 2: Analyze with Claude
        logger.info("🧠 Analyzing with Claude...")
        analysis = await self.decision_engine.analyze(system_state)
        
        # STEP 3: Execute high-confidence actions
        actions_taken = []
        if analysis.get('actions_needed'):
            logger.info(f"⚡ Executing {len(analysis['actions'])} actions...")
            for action in analysis['actions']:
                if action['confidence'] >= self.jarvis.confidence_threshold:
                    result = await self.executor.execute(action)
                    actions_taken.append(result)
        
        # STEP 4: Update memory
        await self.memory.store_heartbeat(system_state, analysis, actions_taken)
        
        # STEP 5: Log heartbeat
        await self.jarvis.log_heartbeat(system_state, analysis, actions_taken)
        
        # STEP 6: Update state
        await self.jarvis.increment_heartbeat()
        
        duration = (datetime.now() - heartbeat_start).total_seconds()
        
        if not analysis.get('actions_needed'):
            logger.info(f"✅ HEARTBEAT_OK - All systems healthy ({duration:.1f}s)\n")
        else:
            logger.info(f"⚠️ ACTIONS_TAKEN - {len(actions_taken)} improvements executed ({duration:.1f}s)\n")
    
    async def bootstrap_jarvis(self):
        """First-time setup - Jarvis builds his own infrastructure"""
        logger.info("🏗️ Bootstrap sequence starting...")
        
        logger.info("1️⃣ Auditing existing systems...")
        existing = await self.monitor.audit_existing_systems()
        
        logger.info("2️⃣ Analyzing own needs...")
        needs = await self.decision_engine.assess_jarvis_needs(existing)
        
        logger.info("3️⃣ Building core infrastructure...")
        for component in needs['required_components']:
            logger.info(f"   Building: {component['name']}")
            await self.executor.build_component(component)
        
        logger.info("4️⃣ Registering existing businesses...")
        await self.jarvis.register_business({
            'name': 'ConvoScout',
            'description': 'Twitter lead generation bot',
            'status': 'active',
            'mrr': 1500,
            'automation_level': 95
        })
        
        await self.jarvis.register_business({
            'name': 'SupplyScout',
            'description': 'Supply chain intelligence platform',
            'status': 'pilot',
            'mrr': 0,
            'automation_level': 70
        })
        
        logger.info("5️⃣ Registering existing sub-bots...")
        await self.jarvis.register_sub_bot({
            'name': 'ConvoScoutBot',
            'job_description': 'Monitor Twitter 24/7 for leads',
            'schedule': 'continuous',
            'status': 'running'
        })
        
        await self.jarvis.mark_bootstrap_complete()
        
        logger.info("✅ Bootstrap complete! Jarvis is ready.")
        
        await self.jarvis.send_chat_message(
            "👋 Jarvis here! I've completed my initialization and I'm now fully operational.\n\n"
            "I'm monitoring:\n"
            "- ConvoScout (active, $1,500 MRR)\n"
            "- SupplyScout (pilot phase)\n\n"
            "Running continuous system health checks every 10 minutes.\n\n"
            "What would you like me to focus on first?"
        )


async def main():
    """Main entry point"""
    orchestrator = JarvisOrchestrator()
    await orchestrator.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Jarvis shutting down gracefully...")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}", exc_info=True)
        sys.exit(1)