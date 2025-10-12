import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import { ReactNode } from 'react';

interface FlashcardCardProps {
   children: [ReactNode, ReactNode];
   isFlipped: boolean;
   onFlip: () => void;
   className?: string;
}

export function FlashcardCard({
   children,
   isFlipped,
   onFlip,
   className,
}: FlashcardCardProps) {
   const [front, back] = children;

   return (
      <div className={cn('flashcard-container', className)}>
         <div className={cn('flashcard-inner w-full')} onClick={onFlip}>
            {/* Front Side */}
            <div className="flashcard-front">
               <Card
                  className={cn(
                     'h-full cursor-pointer hover:shadow-lg transition-shadow',
                     isFlipped ? 'hidden' : ''
                  )}
               >
                  <CardContent className="p-8 h-full flex flex-col justify-center">
                     {front}
                  </CardContent>
               </Card>
            </div>

            {/* Back Side */}
            <div className="flashcard-back">
               <Card
                  className={cn(
                     'h-full cursor-pointer hover:shadow-lg transition-shadow',
                     isFlipped ? '' : 'hidden'
                  )}
               >
                  <CardContent className="p-8 h-full flex flex-col justify-center">
                     {back}
                  </CardContent>
               </Card>
            </div>
         </div>
      </div>
   );
}
