/** Maps an ImpactStory / ValidatedPractice outcome to display metadata. */
export function outcomeToDisplay(outcome: string | undefined): {
  text: string;
  cls: string;
  icon: string;
} {
  switch (outcome) {
    case 'resolved':   return { text: 'Résolu',           cls: 'resolved',   icon: 'check_circle' };
    case 'improving':  return { text: 'En amélioration',  cls: 'improved',   icon: 'trending_up' };
    case 'monitoring': return { text: 'Surveillance',     cls: 'monitoring', icon: 'visibility' };
    case 'active':
    default:           return { text: '🚨 En Cours',      cls: 'active',     icon: 'warning' };
  }
}

/** Maps category enum to icon name + CSS color. */
export function categoryToIcon(category: string | undefined): {
  iconName: string;
  iconColor: string;
} {
  switch (category) {
    case 'refrigeration': return { iconName: 'thermostat',       iconColor: '#EF4444' };
    case 'stock':         return { iconName: 'inventory_2',      iconColor: '#F59E0B' };
    case 'supplier':      return { iconName: 'local_shipping',   iconColor: '#3B82F6' };
    case 'process':       return { iconName: 'emoji_events',     iconColor: '#10B981' };
    default:              return { iconName: 'category',         iconColor: '#64748B' };
  }
}
