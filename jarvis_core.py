"""
Jarvis Core - The main brain
Handles state, database connections, core functionality
"""

import os
from datetime import datetime
from supabase import create_client, Client
from anthropic import Anthropic
import logging

logger = logging.getLogger(__name__)


class JarvisCore:
    """Core Jarvis functionality"""
    
    def __init__(self):
        # Supabase client
        self.supabase: Client = create_client(
            os.environ['SUPABASE_URL'],
            os.environ['SUPABASE_SERVICE_ROLE_KEY']
        )
        
        # Anthropic client
        self.claude = Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
        
        # State
        self.state = None
        self.tyler_profile = None
        self.confidence_threshold = 85
        
    async def initialize(self):
        """Load state and profile from database"""
        logger.info("🧠 Loading Jarvis state...")
        
        # Load Jarvis state
        result = self.supabase.table('jarvis_state').select('*').limit(1).execute()
        if result.data:
            self.state = result.data[0]
            self.confidence_threshold = self.state.get('personality', {}).get('confidence_threshold', 85)
        else:
            self.state = await self.create_initial_state()
        
        # Load Tyler's profile
        result = self.supabase.table('tyler_profile').select('*').limit(1).execute()
        if result.data:
            self.tyler_profile = result.data[0]
        else:
            logger.warning("⚠️ No Tyler profile found - using defaults")
            self.tyler_profile = self.get_default_profile()
        
        logger.info(f"✅ Loaded state - Heartbeat #{self.state.get('total_heartbeats', 0)}")
    
    async def needs_bootstrap(self):
        """Check if Jarvis needs initial setup"""
        result = self.supabase.table('jarvis_businesses').select('id').limit(1).execute()
        return len(result.data) == 0
    
    async def create_initial_state(self):
        """Create initial Jarvis state"""
        state = {
            'personality': {
                'name': 'Jarvis',
                'role': 'AI Business Partner',
                'autonomy_level': 70,
                'confidence_threshold': 85
            },
            'goals': [
                'Maximize portfolio MRR',
                'Build autonomous businesses',
                'Minimize Tyler\'s time required',
                'Discover opportunities'
            ],
            'last_heartbeat': datetime.now().isoformat(),
            'total_heartbeats': 0,
            'decisions_made': 0
        }
        
        result = self.supabase.table('jarvis_state').insert(state).execute()
        return result.data[0]
    
    def get_default_profile(self):
        """Default Tyler profile if none exists"""
        return {
            'profile_data': {
                'name': 'Tyler Fritz',
                'company': 'True North AI LLC'
            },
            'goals': {
                'short_term': ['Build Jarvis', 'Scale ConvoScout'],
                'long_term': ['AI business empire', 'Financial freedom']
            },
            'constraints': {
                'monthly_budget': 500,
                'approval_threshold': 100
            }
        }
    
    async def get_heartbeat_count(self):
        """Get current heartbeat count"""
        if not self.state:
            return 0
        return self.state.get('total_heartbeats', 0)
    
    async def increment_heartbeat(self):
        """Increment heartbeat counter"""
        new_count = await self.get_heartbeat_count() + 1
        
        self.supabase.table('jarvis_state').update({
            'total_heartbeats': new_count,
            'last_heartbeat': datetime.now().isoformat()
        }).eq('id', self.state['id']).execute()
        
        if self.state:
            self.state['total_heartbeats'] = new_count
    
    async def log_heartbeat(self, system_state, analysis, actions_taken):
        """Log heartbeat to database"""
        self.supabase.table('jarvis_heartbeat_logs').insert({
            'timestamp': datetime.now().isoformat(),
            'system_state': system_state,
            'decisions_made': analysis.get('decisions', []),
            'actions_taken': actions_taken,
            'issues_detected': analysis.get('issues_detected', [])
        }).execute()
    
    async def send_chat_message(self, message):
        """Send a message to Tyler in chat"""
        self.supabase.table('jarvis_conversations').insert({
            'message_from': 'jarvis',
            'message_text': message,
            'timestamp': datetime.now().isoformat()
        }).execute()
        
        logger.info(f"💬 Sent message to Tyler: {message[:100]}...")
    
    async def register_business(self, business_data):
        """Register a business in the portfolio"""
        self.supabase.table('jarvis_businesses').insert(business_data).execute()
        logger.info(f"✅ Registered business: {business_data['name']}")
    
    async def register_sub_bot(self, bot_data):
        """Register a sub-bot"""
        self.supabase.table('jarvis_sub_bots').insert(bot_data).execute()
        logger.info(f"✅ Registered sub-bot: {bot_data['name']}")
    
    async def mark_bootstrap_complete(self):
        """Mark bootstrap as complete"""
        self.supabase.table('jarvis_state').update({
            'personality': {
                **self.state.get('personality', {}),
                'bootstrapped': True
            }
        }).eq('id', self.state['id']).execute()
    
    def call_claude(self, system_prompt, user_prompt, model='claude-sonnet-4-20250514'):
        """Call Claude for analysis"""
        try:
            response = self.claude.messages.create(
                model=model,
                max_tokens=4000,
                system=system_prompt,
                messages=[{
                    'role': 'user',
                    'content': user_prompt
                }]
            )
            
            return response.content[0].text
        
        except Exception as e:
            logger.error(f"❌ Claude API error: {e}")
            return None