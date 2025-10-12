import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import { ComponentType } from 'react';

interface RatingOption {
   value: number;
   icon: ComponentType<{ className?: string }>;
   label: string;
   description: string;
   color: string;
   bgColor: string;
}

interface RatingSelectorProps {
   options: RatingOption[];
   selectedValue: number | null;
   onSelect: (value: number) => void;
   className?: string;
}

export function RatingSelector({
   options,
   selectedValue,
   onSelect,
   className,
}: RatingSelectorProps) {
   return (
      <div className={cn('space-y-4', className)}>
         <div className="grid grid-cols-5 gap-2">
            {options.map((option) => {
               const IconComponent = option.icon;
               return (
                  <Button
                     key={option.value}
                     variant="outline"
                     size="sm"
                     onClick={() => onSelect(option.value)}
                     className={cn(
                        'flex flex-col gap-1 py-4 h-auto transition-all duration-200',
                        option.bgColor,
                        selectedValue === option.value && 'ring-2 ring-blue-500'
                     )}
                  >
                     <IconComponent className={cn('h-5 w-5', option.color)} />
                     <span className="text-xs font-medium">{option.label}</span>
                  </Button>
               );
            })}
         </div>

         {selectedValue !== null && (
            <div className="text-xs text-gray-500 text-center font-medium">
               {options.find((opt) => opt.value === selectedValue)?.description}
            </div>
         )}
      </div>
   );
}
