# Learning Activities Components

## Flashcard Component

A comprehensive flashcard component designed for spaced repetition learning using the SM-2 algorithm.

### Features

- ⏱️ **Built-in Timer**: Tracks time spent studying each card
- 🔄 **Card Flipping**: Click to reveal answers
- ⭐ **SM-2 Rating System**: 5-point rating system for spaced repetition
- 🎨 **Beautiful UI**: Clean, modern design with intuitive icons
- 📱 **Responsive Design**: Works on all device sizes
- 🎯 **Difficulty Indicators**: Visual difficulty badges
- 🏷️ **Topic Tags**: Categorize cards by subject

### Usage

```tsx
import Flashcard, { FlashcardData, FlashcardFeedback } from '@/components/learning-activities/Flashcard';

const sampleCard: FlashcardData = {
  id: "1",
  question: "What is the capital of France?",
  answer: "Paris",
  difficulty: "easy",
  topic: "Geography"
};

function MyComponent() {
  const handleCardComplete = (feedback: FlashcardFeedback) => {
    console.log('Card completed:', feedback);
    // feedback.cardId - the card ID
    // feedback.timeSpent - time in seconds
    // feedback.rating - 1-5 rating for SM-2 algorithm
  };

  return (
    <Flashcard
      flashcard={sampleCard}
      onComplete={handleCardComplete}
    />
  );
}
```

### Props

#### FlashcardData
```typescript
type FlashcardData = {
  id: string;                           // Unique identifier
  question: string;                     // The question text
  answer: string;                       // The answer text
  difficulty: "easy" | "medium" | "hard"; // Difficulty level
  topic: string;                        // Subject/topic category
};
```

#### FlashcardFeedback
```typescript
type FlashcardFeedback = {
  cardId: string;    // The card's ID
  timeSpent: number; // Time spent in seconds
  rating: 1 | 2 | 3 | 4 | 5; // SM-2 spaced repetition rating
};
```

#### Component Props
```typescript
type FlashcardProps = {
  flashcard: FlashcardData;                        // The flashcard data
  onComplete: (feedback: FlashcardFeedback) => void; // Completion callback
  className?: string;                              // Optional CSS classes
};
```

### SM-2 Rating System

The component uses a 5-point rating system based on the SM-2 spaced repetition algorithm:

| Rating | Label | Icon | Description |
|--------|-------|------|-------------|
| 1 | Again | 😞 | Complete blackout - need to see this card again soon |
| 2 | Hard | 😐 | Incorrect response; correct one remembered |
| 3 | Good | 🙂 | Correct response with serious difficulty |
| 4 | Easy | 👍 | Correct response with some difficulty |
| 5 | Perfect | ⭐ | Perfect response - can wait longer to review |

### Timer Functionality

- Timer starts when card is displayed
- Shows on both front and back of card
- Stops automatically when card is flipped
- Time is recorded in the feedback callback
- Visual indicators show timer status

### Styling

The component uses Tailwind CSS and follows the app's design system:

- **Colors**: Semantic color coding for difficulty and ratings
- **Typography**: Clear, readable fonts with proper hierarchy
- **Spacing**: Consistent spacing using Tailwind utilities
- **Animations**: Smooth transitions and hover effects
- **Accessibility**: Proper contrast ratios and focus states

### Demo

Visit `/flashcards` to see the component in action with sample data.

The demo includes:
- Multiple sample flashcards
- Progress tracking
- Session statistics
- Card navigation
- Performance analytics

### Integration with SM-2 Algorithm

The feedback data can be used to implement spaced repetition scheduling:

```typescript
const handleCardComplete = (feedback: FlashcardFeedback) => {
  // Use feedback.rating to calculate next review date
  // Use feedback.timeSpent to track learning efficiency
  // Use feedback.cardId to update card statistics

  scheduleNextReview(feedback.cardId, feedback.rating);
  updateCardStats(feedback.cardId, feedback.timeSpent);
};
```

### Customization

The component is highly customizable:

- **Themes**: Easy to modify colors via Tailwind classes
- **Layout**: Responsive grid system adapts to content
- **Icons**: Uses Lucide React icons (easily replaceable)
- **Animations**: Built-in transitions can be modified
- **Content**: Supports rich text in questions and answers

### Accessibility

The component includes:

- Keyboard navigation support
- Screen reader friendly structure
- High contrast color schemes
- Focus management
- ARIA labels where appropriate
