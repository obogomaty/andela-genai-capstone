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
import {
   CheckCircle,
   XCircle,
   Clock,
   Brain,
   ThumbsUp,
   ThumbsDown,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { Timer } from '@/components/ui/timer';
import { DifficultyBadge } from '@/components/ui/difficulty-badge';

export type TrueFalseQuestion = {
   id: string;
   statement: string;
   is_true: boolean;
   correction: string | null;
   difficulty: 'easy' | 'medium' | 'hard';
};

export type TrueFalseFeedback = {
   questionId: string;
   timeSpent: number; // in seconds
   isCorrect: boolean;
   selectedAnswer: boolean;
   correctAnswer: boolean;
};

type TrueFalseQuestionProps = {
   question: TrueFalseQuestion;
   onComplete: (feedback: TrueFalseFeedback) => void;
   className?: string;
   showTimer?: boolean; // Optional timer display
};

export default function TrueFalseQuestion({
   question,
   onComplete,
   className,
   showTimer = true,
}: TrueFalseQuestionProps) {
   const [selectedAnswer, setSelectedAnswer] = useState<boolean | null>(null);
   const [timeSpent, setTimeSpent] = useState(0);
   const [isSubmitted, setIsSubmitted] = useState(false);

   const isCorrect = selectedAnswer === question.is_true;

   const handleAnswerSelect = (answer: boolean) => {
      if (!isSubmitted) {
         setSelectedAnswer(answer);
      }
   };

   const handleSubmit = () => {
      if (selectedAnswer !== null) {
         setIsSubmitted(true);
         onComplete({
            questionId: question.id,
            timeSpent,
            isCorrect,
            selectedAnswer,
            correctAnswer: question.is_true,
         });
      }
   };

   const handleRestart = () => {
      setSelectedAnswer(null);
      setTimeSpent(0);
      setIsSubmitted(false);
   };

   return (
      <div className={cn('w-full max-w-2xl mx-auto', className)}>
         {/* Question Header */}
         <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
               <Brain className="h-5 w-5 text-blue-600" />
               <Badge variant="secondary" className="font-medium">
                  True or False
               </Badge>
               <DifficultyBadge difficulty={question.difficulty} />
            </div>

            {/* Timer (optional) */}
            {showTimer && (
               <Timer
                  isRunning={!isSubmitted}
                  initialTime={timeSpent}
                  onTimeUpdate={setTimeSpent}
               />
            )}
         </div>

         <Card className="w-full">
            <CardHeader>
               <CardTitle className="text-xl font-semibold text-gray-800 leading-relaxed">
                  {question.statement}
               </CardTitle>
            </CardHeader>

            <CardContent className="space-y-6">
               {!isSubmitted ? (
                  /* Answer Selection */
                  <div className="space-y-4">
                     <p className="text-center text-gray-600 mb-6">
                        Is this statement true or false?
                     </p>

                     <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <Button
                           variant={
                              selectedAnswer === true ? 'default' : 'outline'
                           }
                           className={cn(
                              'h-24 flex flex-col items-center justify-center p-4 transition-all duration-200',
                              selectedAnswer === true
                                 ? 'text-white'
                                 : 'hover:bg-gray-50'
                           )}
                           onClick={() => handleAnswerSelect(true)}
                           disabled={isSubmitted}
                        >
                           <ThumbsUp className="h-8 w-8 mb-2 text-green-600" />
                           <span className="font-medium text-lg">True</span>
                        </Button>

                        <Button
                           variant={
                              selectedAnswer === false ? 'default' : 'outline'
                           }
                           className={cn(
                              'h-24 flex flex-col items-center justify-center p-4 transition-all duration-200',
                              selectedAnswer === false
                                 ? 'text-white'
                                 : 'hover:bg-gray-50'
                           )}
                           onClick={() => handleAnswerSelect(false)}
                           disabled={isSubmitted}
                        >
                           <ThumbsDown className="h-8 w-8 mb-2 text-red-600" />
                           <span className="font-medium text-lg">False</span>
                        </Button>
                     </div>
                  </div>
               ) : (
                  /* Result Display */
                  <div className="space-y-6">
                     {/* Result Status */}
                     <div
                        className={cn(
                           'flex flex-col items-center justify-center gap-3 p-6 rounded-lg',
                           isCorrect ? 'bg-green-50' : 'bg-red-50'
                        )}
                     >
                        <div
                           className={cn(
                              'flex items-center gap-3 text-lg font-semibold',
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

                        <p className="text-gray-700 text-center">
                           The statement is{' '}
                           <span
                              className={cn(
                                 'font-semibold',
                                 question.is_true
                                    ? 'text-green-600'
                                    : 'text-red-600'
                              )}
                           >
                              {question.is_true ? 'TRUE' : 'FALSE'}
                           </span>
                        </p>
                     </div>

                     {/* Correction (only for false statements or wrong answers) */}
                     {(!isCorrect || !question.is_true) &&
                        question.correction && (
                           <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                              <h4 className="font-medium text-blue-800 mb-2 flex items-center gap-2">
                                 <Brain className="h-4 w-4" />
                                 Explanation:
                              </h4>
                              <p className="text-blue-700 text-sm leading-relaxed">
                                 {question.correction}
                              </p>
                           </div>
                        )}

                     {/* Additional feedback for correct true statements */}
                     {isCorrect && question.is_true && !question.correction && (
                        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                           <h4 className="font-medium text-green-800 mb-2 flex items-center gap-2">
                              <CheckCircle className="h-4 w-4" />
                              Great job!
                           </h4>
                           <p className="text-green-700 text-sm leading-relaxed">
                              Your understanding is correct!
                           </p>
                        </div>
                     )}
                  </div>
               )}
            </CardContent>

            <CardFooter className="flex flex-col gap-3">
               {!isSubmitted ? (
                  <Button
                     onClick={handleSubmit}
                     disabled={selectedAnswer === null}
                     className="w-full"
                  >
                     Submit Answer
                  </Button>
               ) : (
                  <Button
                     onClick={handleRestart}
                     variant="outline"
                     className="w-full"
                  >
                     Try Another Question
                  </Button>
               )}
            </CardFooter>
         </Card>
      </div>
   );
}
