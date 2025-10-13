'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import {
   Card,
   CardContent,
   CardFooter,
   CardHeader,
   CardTitle,
} from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { CheckCircle, XCircle, Brain } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Timer } from '@/components/ui/timer';

export type MultipleChoiceChoice = {
   text: string;
   is_correct: boolean;
};

export type MultipleChoiceQuestion = {
   id: string;
   question: string;
   choices: MultipleChoiceChoice[];
};

export type MultipleChoiceFeedback = {
   questionId: string;
   timeSpent: number; // in seconds
   isCorrect: boolean;
   selectedChoice: string;
   correctChoice: string;
};

type MultipleChoiceQuestionProps = {
   question: MultipleChoiceQuestion;
   onComplete: (feedback: MultipleChoiceFeedback) => void;
   className?: string;
   shuffleChoices?: boolean;
};

function shuffleArray<T>(array: T[]): T[] {
   const shuffled = [...array];
   for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
   }
   return shuffled;
}

export default function MultipleChoiceQuestion({
   question,
   onComplete,
   className,
   shuffleChoices = true,
}: MultipleChoiceQuestionProps) {
   const [shuffledChoices, setShuffledChoices] = useState<
      MultipleChoiceChoice[]
   >([]);
   const [selectedChoice, setSelectedChoice] = useState<string | null>(null);
   const [timeSpent, setTimeSpent] = useState(0);
   const [isSubmitted, setIsSubmitted] = useState(false);

   const correctChoice =
      question.choices.find((choice) => choice.is_correct)?.text || '';
   const isCorrect = selectedChoice === correctChoice;

   useEffect(() => {
      if (shuffleChoices) {
         setShuffledChoices(shuffleArray(question.choices));
      } else {
         setShuffledChoices(question.choices);
      }
   }, [question.choices, shuffleChoices]);

   const handleChoiceSelect = (choiceText: string) => {
      if (!isSubmitted) {
         setSelectedChoice(choiceText);
      }
   };

   const handleSubmit = () => {
      if (selectedChoice !== null) {
         setIsSubmitted(true);
         onComplete({
            questionId: question.id,
            timeSpent,
            isCorrect,
            selectedChoice,
            correctChoice,
         });
      }
   };

   const handleRestart = () => {
      setSelectedChoice(null);
      setTimeSpent(0);
      setIsSubmitted(false);
      if (shuffleChoices) {
         setShuffledChoices(shuffleArray(question.choices));
      }
   };

   if (shuffledChoices.length === 0) {
      return <div className="w-full max-w-2xl mx-auto">Loading...</div>;
   }

   return (
      <div className={cn('w-full max-w-2xl mx-auto', className)}>
         {/* Question Header */}
         <div className="flex items-center gap-2 mb-4">
            <Brain className="h-5 w-5 text-blue-600" />
            <Badge variant="secondary" className="font-medium">
               Multiple Choice
            </Badge>
         </div>

         <Card className="w-full">
            <CardHeader>
               <CardTitle className="text-xl font-semibold text-gray-800 leading-relaxed">
                  {question.question}
               </CardTitle>
            </CardHeader>

            <CardContent className="space-y-4">
               {/* Timer */}
               <div className="flex justify-end">
                  <Timer
                     isRunning={!isSubmitted}
                     initialTime={timeSpent}
                     onTimeUpdate={setTimeSpent}
                  />
               </div>

               {/* Choices */}
               <div className="space-y-3">
                  {shuffledChoices.map((choice, index) => {
                     const isCorrectChoice = choice.is_correct;
                     const isSelected = selectedChoice === choice.text;
                     const showResult = isSubmitted;

                     let buttonVariant:
                        | 'default'
                        | 'outline'
                        | 'destructive'
                        | 'secondary' = 'outline';
                     let buttonClassName = '';

                     if (showResult) {
                        if (isCorrectChoice) {
                           buttonVariant = 'default';
                           buttonClassName = 'text-white';
                        } else if (isSelected && !isCorrectChoice) {
                           buttonVariant = 'destructive';
                        } else {
                           buttonVariant = 'outline';
                           buttonClassName = 'text-gray-500';
                        }
                     } else if (isSelected) {
                        buttonVariant = 'default';
                        buttonClassName = 'text-white';
                     }

                     return (
                        <Button
                           key={index}
                           variant={buttonVariant}
                           className={cn(
                              'w-full justify-start p-4 text-left h-auto transition-all duration-200',
                              buttonClassName,
                              !showResult && !isSelected && 'hover:bg-gray-50',
                              showResult &&
                                 isCorrectChoice &&
                                 'ring-2 ring-green-500',
                              showResult &&
                                 isSelected &&
                                 !isCorrectChoice &&
                                 'ring-2 ring-red-500'
                           )}
                           onClick={() => handleChoiceSelect(choice.text)}
                           disabled={isSubmitted}
                        >
                           <span className="font-medium">
                              {String.fromCharCode(65 + index)}. {choice.text}
                           </span>

                           {/* Result indicators */}
                           {showResult && isCorrectChoice && (
                              <CheckCircle className="ml-auto h-5 w-5 text-green-500" />
                           )}
                           {showResult && isSelected && !isCorrectChoice && (
                              <XCircle className="ml-auto h-5 w-5 text-red-500" />
                           )}
                        </Button>
                     );
                  })}
               </div>
            </CardContent>

            <CardFooter className="flex flex-col gap-3">
               {!isSubmitted ? (
                  <Button
                     onClick={handleSubmit}
                     disabled={selectedChoice === null}
                     className="w-full"
                  >
                     Submit Answer
                  </Button>
               ) : (
                  <div className="w-full text-center space-y-3">
                     <div
                        className={cn(
                           'flex items-center justify-center gap-2 text-lg font-semibold',
                           isCorrect ? 'text-green-600' : 'text-red-600'
                        )}
                     >
                        {isCorrect ? (
                           <>
                              <CheckCircle className="h-6 w-6" />
                              Correct!
                           </>
                        ) : (
                           <>
                              <XCircle className="h-6 w-6" />
                              Incorrect
                           </>
                        )}
                     </div>

                     {!isCorrect && (
                        <p className="text-sm text-gray-600">
                           The correct answer is:{' '}
                           <span className="font-medium">{correctChoice}</span>
                        </p>
                     )}

                     <Button
                        onClick={handleRestart}
                        variant="outline"
                        className="w-full mt-2"
                     >
                        Try Again
                     </Button>
                  </div>
               )}
            </CardFooter>
         </Card>
      </div>
   );
}
