'use client';

import { useState, useEffect, useRef } from 'react';
import { Button } from '@/components/ui/button';
import {
   Card,
   CardContent,
   CardFooter,
   CardHeader,
   CardTitle,
} from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { CheckCircle, XCircle, Brain, Eye } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Timer } from '@/components/ui/timer';
import { DifficultyBadge } from '@/components/ui/difficulty-badge';

export type FillInTheBlankQuestion = {
   id: string;
   question: string; // Contains [BLANK] placeholder
   answer: string;
   difficulty: 'easy' | 'medium' | 'hard';
   hint?: string; // Optional hint
};

export type FillInTheBlankFeedback = {
   questionId: string;
   timeSpent: number; // in seconds
   isCorrect: boolean;
   userAnswer: string;
   correctAnswer: string;
};

type FillInTheBlankProps = {
   question: FillInTheBlankQuestion;
   onComplete: (feedback: FillInTheBlankFeedback) => void;
   className?: string;
   showTimer?: boolean;
};

export default function FillInTheBlank({
   question,
   onComplete,
   className,
   showTimer = true,
}: FillInTheBlankProps) {
   const [userAnswer, setUserAnswer] = useState('');
   const [timeSpent, setTimeSpent] = useState(0);
   const [isSubmitted, setIsSubmitted] = useState(false);
   const [showHint, setShowHint] = useState(false);
   const [isCorrect, setIsCorrect] = useState(false);

   const inputRef = useRef<HTMLInputElement>(null);

   const checkAnswer = (answer: string): boolean => {
      const cleanUser = answer.trim().toLowerCase().replace(/\s/g, '');
      const cleanCorrect = question.answer
         .trim()
         .toLowerCase()
         .replace(/\s/g, '');

      return cleanUser === cleanCorrect;
   };

   const handleSubmit = () => {
      if (userAnswer.trim() !== '') {
         const correct = checkAnswer(userAnswer);
         setIsCorrect(correct);
         setIsSubmitted(true);

         onComplete({
            questionId: question.id,
            timeSpent,
            isCorrect: correct,
            userAnswer,
            correctAnswer: question.answer,
         });
      }
   };

   const handleRestart = () => {
      setUserAnswer('');
      setTimeSpent(0);
      setIsSubmitted(false);
      setShowHint(false);
      setIsCorrect(false);

      // Focus input after restart
      setTimeout(() => {
         inputRef.current?.focus();
      }, 100);
   };

   const handleShowHint = () => {
      setShowHint(true);
   };

   // Focus input on mount
   useEffect(() => {
      if (inputRef.current && !isSubmitted) {
         inputRef.current.focus();
      }
   }, [isSubmitted]);

   // Replace [BLANK] with input field
   const renderQuestionWithInput = () => {
      const parts = question.question.split('[BLANK]');

      if (parts.length === 1) {
         // No [BLANK] found, just render the question
         return <span>{question.question}</span>;
      }

      return (
         <>
            {parts[0]}
            <span className="inline-flex items-center mx-2">
               <input
                  ref={inputRef}
                  type="text"
                  value={userAnswer}
                  onChange={(e) => setUserAnswer(e.target.value)}
                  disabled={isSubmitted}
                  className={cn(
                     'px-3 py-2 border-2 rounded-md min-w-[120px] text-center font-medium transition-all duration-200',
                     isSubmitted
                        ? isCorrect
                           ? 'border-green-500 bg-green-50 text-green-700'
                           : 'border-red-500 bg-red-50 text-red-700'
                        : 'border-gray-300 focus:border-blue-500 focus:outline-none'
                  )}
                  placeholder="Type your answer..."
               />
            </span>
            {parts[1]}
         </>
      );
   };

   return (
      <div className={cn('w-full max-w-2xl mx-auto', className)}>
         {/* Question Header */}
         <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
               <Brain className="h-5 w-5 text-blue-600" />
               <Badge variant="secondary" className="font-medium">
                  Fill in the Blank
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
                  {renderQuestionWithInput()}
               </CardTitle>
            </CardHeader>

            <CardContent className="space-y-6">
               {/* Hint (if available and not submitted) */}
               {!isSubmitted && question.hint && !showHint && (
                  <div className="text-center">
                     <Button
                        variant="ghost"
                        size="sm"
                        onClick={handleShowHint}
                        className="text-blue-600 hover:text-blue-800 hover:bg-blue-50"
                     >
                        <Eye className="h-4 w-4 mr-2" />
                        Show Hint
                     </Button>
                  </div>
               )}

               {showHint && question.hint && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 text-center">
                     <p className="text-blue-700 text-sm font-medium">
                        Hint: {question.hint}
                     </p>
                  </div>
               )}

               {/* Result Display */}
               {isSubmitted && (
                  <div className="space-y-4">
                     {/* Result Status */}
                     <div
                        className={cn(
                           'flex flex-col items-center justify-center gap-3 p-4 rounded-lg',
                           isCorrect ? 'bg-green-50' : 'bg-red-50'
                        )}
                     >
                        <div
                           className={cn(
                              'flex items-center gap-2 text-lg font-semibold',
                              isCorrect ? 'text-green-600' : 'text-red-600'
                           )}
                        >
                           {isCorrect ? (
                              <>
                                 <CheckCircle className="h-5 w-5" />
                                 Correct!
                              </>
                           ) : (
                              <>
                                 <XCircle className="h-5 w-5" />
                                 Incorrect
                              </>
                           )}
                        </div>

                        {!isCorrect && (
                           <div className="text-center">
                              <p className="text-gray-700 mb-2">
                                 Your answer:{' '}
                                 <span className="font-medium text-red-600">
                                    {userAnswer}
                                 </span>
                              </p>
                              <p className="text-gray-700">
                                 Correct answer:{' '}
                                 <span className="font-medium text-green-600">
                                    {question.answer}
                                 </span>
                              </p>
                           </div>
                        )}
                     </div>

                     {/* Learning tip for incorrect answers */}
                     {!isCorrect && (
                        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                           <p className="text-yellow-700 text-sm text-center">
                              <strong>Tip:</strong> Pay attention to spelling
                              and capitalization. The answer should match
                              exactly as shown above.
                           </p>
                        </div>
                     )}
                  </div>
               )}
            </CardContent>

            <CardFooter className="flex flex-col gap-3">
               {!isSubmitted ? (
                  <div className="w-full space-y-3">
                     <Button
                        onClick={handleSubmit}
                        disabled={userAnswer.trim() === ''}
                        className="w-full"
                     >
                        Submit Answer
                     </Button>

                     {question.hint && !showHint && (
                        <p className="text-center text-sm text-gray-500">
                           Stuck? Click &quot;Show Hint&quot; above for help.
                        </p>
                     )}
                  </div>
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
