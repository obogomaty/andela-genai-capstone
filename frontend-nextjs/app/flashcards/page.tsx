import FlashcardDemo from "@/components/learning-activities/FlashcardDemo";

export default function FlashcardsPage() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
            <div className="pt-8">
                <div className="text-center mb-8">
                    <h1 className="text-4xl font-bold text-gray-900 mb-2">
                        StudyNotes AI Flashcards
                    </h1>
                    <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                        Master your studies with spaced repetition learning.
                        Each card adapts to your knowledge level using the SM-2 algorithm.
                    </p>
                </div>

                <FlashcardDemo />
            </div>
        </div>
    );
}
