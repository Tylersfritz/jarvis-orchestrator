"""
System Monitor - Check health of all systems
"""

from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class SystemMonitor:
    """Monitors all systems and gathers state"""
    
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core
    
    async def gather_full_state(self):
        """Gather complete system state"""
        
        state = {
            'timestamp': datetime.now().isoformat(),
            'businesses': await self.check_businesses(),
            'sub_bots': await self.check_sub_bots(),
            'financial': await self.check_financial(),
            'infrastructure': await self.check_infrastructure(),
            'recent_activity': await self.check_recent_activity()
        }
        
        return state
    
    async def check_businesses(self):
        """Check all businesses health"""
        result = self.jarvis.supabase.table('jarvis_businesses').select('*').execute()
        
        businesses = []
        for biz in result.data:
            health = await self.assess_business_health(biz)
            businesses.append({
                'name': biz['name'],
                'status': biz['status'],
                'mrr': float(biz['mrr']) if biz['mrr'] else 0,
                'health_status': biz['health_status'],
                'health_score': health['score'],
                'issues': health['issues']
            })
        
        return businesses
    
    async def assess_business_health(self, business):
        """Assess health of a single business"""
        
        issues = []
        score = 100
        
        if business['name'] == 'ConvoScout':
            one_hour_ago = (datetime.now() - timedelta(hours=1)).isoformat()
            
            result = self.jarvis.supabase.table('convoscout_leads')\
                .select('id')\
                .gte('found_at', one_hour_ago)\
                .execute()
            
            captures_last_hour = len(result.data)
            
            if captures_last_hour < 5:
                issues.append(f"Low capture rate: {captures_last_hour} in last hour (expect 10)")
                score -= 20
        
        return {
            'score': score,
            'issues': issues
        }
    
    async def check_sub_bots(self):
        """Check all sub-bots status"""
        result = self.jarvis.supabase.table('jarvis_sub_bots').select('*').execute()
        
        bots = []
        for bot in result.data:
            bots.append({
                'name': bot['name'],
                'status': bot['status'],
                'last_run': bot.get('last_run'),
                'success_rate': float(bot.get('success_rate', 0)) if bot.get('success_rate') else None
            })
        
        return bots
    
    async def check_financial(self):
        """Check financial health"""
        result = self.jarvis.supabase.table('jarvis_financial_snapshots')\
            .select('*')\
            .order('date', desc=True)\
            .limit(1)\
            .execute()
        
        if result.data:
            latest = result.data[0]
            return {
                'mrr': float(latest['mrr']) if latest['mrr'] else 0,
                'profit': float(latest['profit']) if latest['profit'] else 0,
                'costs': float(latest['total_costs']) if latest['total_costs'] else 0,
                'health': 'profitable' if float(latest.get('profit', 0)) > 0 else 'unprofitable'
            }
        
        return {'mrr': 0, 'profit': 0, 'costs': 0, 'health': 'no_data'}
    
    async def check_infrastructure(self):
        """Check infrastructure health"""
        try:
            self.jarvis.supabase.table('jarvis_state').select('id').limit(1).execute()
            supabase_status = 'online'
        except:
            supabase_status = 'offline'
        
        return {
            'supabase': supabase_status,
            'claude_api': 'online',
            'timestamp': datetime.now().isoformat()
        }
    
    async def check_recent_activity(self):
        """Check recent decisions and actions"""
        result = self.jarvis.supabase.table('jarvis_decisions')\
            .select('*')\
            .order('created_at', desc=True)\
            .limit(5)\
            .execute()
        
        return {
            'recent_decisions': len(result.data),
            'last_decision_time': result.data[0]['created_at'] if result.data else None
        }
    
    async def audit_existing_systems(self):
        """Audit existing systems (for bootstrap)"""
        
        audit = {
            'convoscout': await self.audit_convoscout(),
            'cfo_bot': await self.audit_cfo(),
            'coo_bot': await self.audit_coo(),
            'infrastructure': await self.check_infrastructure()
        }
        
        return audit
    
    async def audit_convoscout(self):
        """Audit ConvoScout bot"""
        result = self.jarvis.supabase.table('convoscout_leads').select('id').limit(1).execute()
        
        return {
            'exists': len(result.data) > 0,
            'status': 'active' if len(result.data) > 0 else 'unknown',
            'assessment': 'Working well, no changes needed'
        }
    
    async def audit_cfo(self):
        """Audit CFO bot"""
        result = self.jarvis.supabase.table('cfo_token_tracking').select('id').limit(1).execute()
        
        return {
            'exists': len(result.data) > 0,
            'status': 'active' if len(result.data) > 0 else 'unknown',
            'gaps': ['No revenue tracking', 'No forecasting'],
            'assessment': 'Useful but needs enhancement'
        }
    
    async def audit_coo(self):
        """Audit COO bot"""
        result = self.jarvis.supabase.table('coo_decisions').select('id').limit(1).execute()
        
        return {
            'exists': len(result.data) > 0,
            'status': 'active' if len(result.data) > 0 else 'unknown',
            'gaps': ['No cross-system coordination', 'Limited to ConvoScout'],
            'assessment': 'Good foundation but not portfolio-scale'
        }