'use client';

import { useState } from 'react';
import Flashcard, { FlashcardData, FlashcardFeedback } from './Flashcard';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';

// Sample flashcard data
const sampleFlashcards: FlashcardData[] = [
   {
      id: '1',
      question: 'What is the capital of France?',
      answer: 'Paris',
      difficulty: 'easy',
      topic: 'Geography',
   },
   {
      id: '2',
      question: 'What is the time complexity of binary search?',
      answer:
         'O(log n) - Binary search eliminates half of the remaining elements with each comparison, leading to logarithmic time complexity.',
      difficulty: 'medium',
      topic: 'Computer Science',
   },
   {
      id: '3',
      question: 'Explain the concept of photosynthesis.',
      answer:
         'Photosynthesis is the process by which green plants and some other organisms use sunlight to synthesize foods with the help of carbon dioxide and water.',
      difficulty: 'hard',
      topic: 'Biology',
   },
   {
      id: '4',
      question: "Who wrote 'Romeo and Juliet'?",
      answer: 'William Shakespeare',
      difficulty: 'easy',
      topic: 'Literature',
   },
   {
      id: '5',
      question: 'What is the derivative of sin(x)?',
      answer: 'cos(x)',
      difficulty: 'medium',
      topic: 'Mathematics',
   },
];

export default function FlashcardDemo() {
   const [currentCardIndex, setCurrentCardIndex] = useState(0);
   const [feedback, setFeedback] = useState<FlashcardFeedback[]>([]);
   const [showStats, setShowStats] = useState(false);

   const currentCard = sampleFlashcards[currentCardIndex];

   const handleCardComplete = (cardFeedback: FlashcardFeedback) => {
      setFeedback((prev) => [...prev, cardFeedback]);
      console.log(cardFeedback);
      // Auto-advance to next card after a brief delay
      setTimeout(() => {
         if (currentCardIndex < sampleFlashcards.length - 1) {
            setCurrentCardIndex(currentCardIndex + 1);
         } else {
            setShowStats(true);
         }
      }, 1500);
   };

   const resetDemo = () => {
      setCurrentCardIndex(0);
      setFeedback([]);
      setShowStats(false);
   };

   const goToCard = (index: number) => {
      setCurrentCardIndex(index);
      setShowStats(false);
   };

   if (showStats) {
      const avgTime =
         feedback.reduce((sum, f) => sum + f.timeSpent, 0) / feedback.length;
      const avgRating =
         feedback.reduce((sum, f) => sum + f.rating, 0) / feedback.length;

      return (
         <div className="container mx-auto p-8 space-y-6">
            <Card>
               <CardHeader>
                  <CardTitle>Study Session Complete! 🎉</CardTitle>
               </CardHeader>
               <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                     <div className="text-center p-4 bg-blue-50 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">
                           {feedback.length}
                        </div>
                        <div className="text-sm text-gray-600">
                           Cards Completed
                        </div>
                     </div>
                     <div className="text-center p-4 bg-green-50 rounded-lg">
                        <div className="text-2xl font-bold text-green-600">
                           {Math.round(avgTime)}s
                        </div>
                        <div className="text-sm text-gray-600">
                           Average Time
                        </div>
                     </div>
                     <div className="text-center p-4 bg-purple-50 rounded-lg">
                        <div className="text-2xl font-bold text-purple-600">
                           {avgRating.toFixed(1)}/5
                        </div>
                        <div className="text-sm text-gray-600">
                           Average Rating
                        </div>
                     </div>
                  </div>

                  <div className="space-y-2 mb-6">
                     <h3 className="font-semibold">Card Performance:</h3>
                     {feedback.map((f, index) => (
                        <div
                           key={f.cardId}
                           className="flex justify-between items-center p-2 bg-gray-50 rounded"
                        >
                           <span className="text-sm">Card {index + 1}</span>
                           <div className="flex gap-4 text-sm">
                              <span>Time: {f.timeSpent}s</span>
                              <span>Rating: {f.rating}/5</span>
                           </div>
                        </div>
                     ))}
                  </div>

                  <Button onClick={resetDemo} className="w-full">
                     Start New Session
                  </Button>
               </CardContent>
            </Card>
         </div>
      );
   }

   return (
      <div className="container mx-auto p-8 space-y-6">
         {/* Progress indicator */}
         <div className="text-center">
            <div className="text-sm text-gray-600 mb-2">
               Card {currentCardIndex + 1} of {sampleFlashcards.length}
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
               <div
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{
                     width: `${((currentCardIndex + 1) / sampleFlashcards.length) * 100}%`,
                  }}
               />
            </div>
         </div>

         {/* Card navigation */}
         <div className="flex justify-center gap-2 flex-wrap">
            {sampleFlashcards.map((_, index) => (
               <Button
                  key={index}
                  variant={index === currentCardIndex ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => goToCard(index)}
                  className="w-10 h-10 p-0"
               >
                  {index + 1}
               </Button>
            ))}
         </div>

         {/* Main flashcard */}
         <Flashcard
            flashcard={currentCard}
            onComplete={handleCardComplete}
            className="animate-in slide-in-from-right-4 duration-300"
            key={currentCard.id}
         />

         {/* Demo controls */}
         <div className="flex justify-center gap-4">
            <Button variant="outline" onClick={resetDemo}>
               Reset Demo
            </Button>
            <Button
               variant="outline"
               onClick={() => setShowStats(true)}
               disabled={feedback.length === 0}
            >
               View Stats ({feedback.length} completed)
            </Button>
         </div>
      </div>
   );
}
