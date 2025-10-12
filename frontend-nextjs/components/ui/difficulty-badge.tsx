import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const DIFFICULTY_CONFIG = {
   easy: { color: 'bg-green-100 text-green-800', label: 'Easy' },
   medium: { color: 'bg-yellow-100 text-yellow-800', label: 'Medium' },
   hard: { color: 'bg-red-100 text-red-800', label: 'Hard' },
} as const;

interface DifficultyBadgeProps {
   difficulty: keyof typeof DIFFICULTY_CONFIG;
   className?: string;
}

export function DifficultyBadge({
   difficulty,
   className,
}: DifficultyBadgeProps) {
   const config = DIFFICULTY_CONFIG[difficulty];
   return <Badge className={cn(config.color, className)}>{config.label}</Badge>;
}
