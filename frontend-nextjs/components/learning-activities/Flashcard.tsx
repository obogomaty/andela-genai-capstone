'use client';

import { useState, useRef, useEffect } from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
   Brain,
   Star,
   Clock,
   RotateCcw,
   Frown,
   Meh,
   Smile,
   ThumbsUp,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { FlashcardCard } from './FlashcardCard';

import { Timer } from '@/components/ui/timer';
import { RatingSelector } from '@/components/ui/rating-selector';
import { DifficultyBadge } from '@/components/ui/difficulty-badge';

export type FlashcardData = {
   id: string;
   question: string;
   answer: string;
   difficulty: 'easy' | 'medium' | 'hard';
   topic: string;
};

export type FlashcardFeedback = {
   cardId: string;
   timeSpent: number; // in seconds
   rating: 1 | 2 | 3 | 4 | 5; // SM-2 spaced repetition rating
};

type FlashcardProps = {
   flashcard: FlashcardData;
   onComplete: (feedback: FlashcardFeedback) => void;
   className?: string;
};

const RATING_CONFIG = {
   1: {
      icon: Frown,
      label: 'Again',
      description: 'Complete blackout',
      color: 'text-red-500',
      bgColor: 'bg-red-50 hover:bg-red-100 border-red-200',
   },
   2: {
      icon: Meh,
      label: 'Hard',
      description: 'Incorrect response; correct one remembered',
      color: 'text-orange-500',
      bgColor: 'bg-orange-50 hover:bg-orange-100 border-orange-200',
   },
   3: {
      icon: Smile,
      label: 'Good',
      description: 'Correct response with serious difficulty',
      color: 'text-yellow-500',
      bgColor: 'bg-yellow-50 hover:bg-yellow-100 border-yellow-200',
   },
   4: {
      icon: ThumbsUp,
      label: 'Easy',
      description: 'Correct response with some difficulty',
      color: 'text-blue-500',
      bgColor: 'bg-blue-50 hover:bg-blue-100 border-blue-200',
   },
   5: {
      icon: Star,
      label: 'Perfect',
      description: 'Perfect response',
      color: 'text-green-500',
      bgColor: 'bg-green-50 hover:bg-green-100 border-green-200',
   },
} as const;

export default function Flashcard({
   flashcard,
   onComplete,
   className,
}: FlashcardProps) {
   const [isFlipped, setIsFlipped] = useState(false);
   const [timeSpent, setTimeSpent] = useState(0);
   const [selectedRating, setSelectedRating] = useState<
      1 | 2 | 3 | 4 | 5 | null
   >(null);

   const handleFlip = () => {
      if (!isFlipped) {
         setIsFlipped(true);
      }
   };

   const handleRating = (rating: 1 | 2 | 3 | 4 | 5) => {
      setSelectedRating(rating);
      onComplete({ cardId: flashcard.id, timeSpent, rating });
   };

   const handleRestart = () => {
      setIsFlipped(false);
      setTimeSpent(0);
      setSelectedRating(null);
   };

   const ratingOptions = Object.entries(RATING_CONFIG).map(([key, config]) => ({
      value: parseInt(key),
      icon: config.icon,
      label: config.label,
      description: config.description,
      color: config.color,
      bgColor: config.bgColor,
   }));

   return (
      <div className={cn('w-full max-w-2xl mx-auto', className)}>
         {/* Card Header */}
         <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
               <Brain className="h-5 w-5 text-blue-600" />
               <Badge variant="secondary" className="font-medium">
                  {flashcard.topic}
               </Badge>
               <DifficultyBadge difficulty={flashcard.difficulty} />
            </div>

            <Timer
               isRunning={!isFlipped}
               initialTime={timeSpent}
               onTimeUpdate={setTimeSpent}
            />
         </div>

         {/* Flashcard with proper flip */}
         <FlashcardCard isFlipped={isFlipped} onFlip={handleFlip}>
            {/* Front content */}
            <div className="text-center space-y-6">
               <div className="flex justify-center">
                  <div className="p-3 bg-blue-100 rounded-full">
                     <Brain className="h-8 w-8 text-blue-600" />
                  </div>
               </div>
               <h2 className="text-2xl font-semibold text-gray-800 leading-relaxed">
                  {flashcard.question}
               </h2>
               <p className="text-gray-500 text-sm flex items-center justify-center gap-2">
                  <Clock className="h-4 w-4" />
                  Click to reveal answer
               </p>
            </div>

            {/* Back content */}
            <div className="space-y-6">
               <div className="text-center space-y-4">
                  <div className="p-2 bg-green-100 rounded-full w-fit mx-auto">
                     <Star className="h-6 w-6 text-green-600" />
                  </div>
                  <div className="space-y-2">
                     <h3 className="text-lg font-medium text-gray-600">
                        Answer:
                     </h3>
                     <p className="text-xl font-semibold text-gray-800 leading-relaxed">
                        {flashcard.answer}
                     </p>
                  </div>
               </div>

               <RatingSelector
                  options={ratingOptions}
                  selectedValue={selectedRating}
                  onSelect={handleRating}
               />

               <div className="flex justify-center pt-4">
                  <Button
                     variant="outline"
                     onClick={(e) => {
                        e.stopPropagation();
                        handleRestart();
                     }}
                     className="flex items-center gap-2"
                  >
                     <RotateCcw className="h-4 w-4" />
                     Try Again
                  </Button>
               </div>
            </div>
         </FlashcardCard>

         <div className="mt-4 text-center text-sm text-gray-500">
            {!isFlipped
               ? 'Study the question carefully'
               : 'Rate your knowledge to continue'}
         </div>
      </div>
   );
}
