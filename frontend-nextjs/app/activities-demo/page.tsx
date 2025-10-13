'use client';
import FlashcardDemo from '@/components/learning-activities/FlashcardDemo';
import MultipleChoiceQuestion, {
   MultipleChoiceFeedback,
} from '@/components/learning-activities/MultipleChoiceQuestion';
import TrueFalseQuestion, {
   TrueFalseFeedback,
} from '@/components/learning-activities/TrueFalseQuestion';
import FillInTheBlank, {
   FillInTheBlankFeedback,
} from '@/components/learning-activities/FillInTheBlank';

const fillBlankQuestion = {
   id: '6b672cbc-e9b6-4b07-8312-2da50fae05f2',
   difficulty: 'medium',
   question:
      'According to the law of demand, when the price of a good rises, the quantity demanded falls, assuming [BLANK] (all else equal).',
   answer: 'ceteris paribus',
};

const handleFillBlankComplete = (feedback: FillInTheBlankFeedback) => {
   console.log('Fill-in-the-blank feedback:', feedback);
};

// In your quiz component
const questionData = {
   id: '1169f9ab-eed5-42ae-9d7c-6e0e66c1a430',
   question:
      "According to the provided text, which of the following individuals is credited with discovering the theory of wind energy and formulating Betz's Law?",
   choices: [
      { text: 'James Blyth', is_correct: false },
      { text: 'Charles F. Brush', is_correct: false },
      { text: 'Albert Betz', is_correct: true },
      { text: 'Lucien Gaulard', is_correct: false },
   ],
};

const trueFalseQuestion = {
   id: '635ccce6-c24e-430a-91be-d9772ac353ce',
   difficulty: 'medium',
   statement:
      "Albert Betz's law states that the maximum possible efficiency of a wind turbine is approximately 75%.",
   is_true: false,
   correction:
      "Betz's law states that the maximum possible efficiency of a wind turbine is 59.3%.",
};

const handleTrueFalseComplete = (feedback: TrueFalseFeedback) => {
   console.log('True/False feedback:', feedback);
};

const handleQuizComplete = (feedback: MultipleChoiceFeedback) => {
   console.log('Quiz feedback:', feedback);
   // Send to backend for scoring/analysis
};
export default function FlashcardsPage() {
   return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
         <div className="pt-8">
            <div className="text-center mb-8">
               <h1 className="text-4xl font-bold text-gray-900 mb-2">
                  StudyNotes AI Flashcards
               </h1>
               <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                  Master your studies with spaced repetition learning. Each card
                  adapts to your knowledge level using the SM-2 algorithm.
               </p>
            </div>

            <FlashcardDemo />
         </div>

         <MultipleChoiceQuestion
            question={questionData}
            onComplete={handleQuizComplete}
         />

         <TrueFalseQuestion
            question={trueFalseQuestion}
            onComplete={handleTrueFalseComplete}
         />

         <p />
         <FillInTheBlank
            question={fillBlankQuestion}
            onComplete={handleFillBlankComplete}
         />
      </div>
   );
}
