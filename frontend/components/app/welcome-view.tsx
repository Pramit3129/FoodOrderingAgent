import { Button } from '@/components/livekit/button';

function FoodIcon() {
  return (
    <div className="animate-bounce-slow">
      <svg
        width="80"
        height="80"
        viewBox="0 0 80 80"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="mb-6 size-20 text-primary"
      >
        {/* Pizza slice */}
        <path
          d="M40 15L65 55H15L40 15Z"
          fill="currentColor"
          opacity="0.9"
        />
        {/* Pizza toppings */}
        <circle cx="35" cy="35" r="3" fill="oklch(0.7 0.2 15)" />
        <circle cx="45" cy="40" r="2.5" fill="oklch(0.6 0.15 5)" />
        <circle cx="38" cy="45" r="2" fill="oklch(0.8 0.1 85)" />
        <circle cx="48" cy="50" r="2.5" fill="oklch(0.7 0.2 15)" />
        {/* Hamburger */}
        <ellipse cx="25" cy="25" rx="12" ry="4" fill="oklch(0.65 0.15 35)" />
        <ellipse cx="25" cy="30" rx="11" ry="3" fill="oklch(0.4 0.1 110)" />
        <ellipse cx="25" cy="34" rx="10" ry="2.5" fill="oklch(0.8 0.05 60)" />
        <ellipse cx="25" cy="38" rx="12" ry="4" fill="oklch(0.65 0.15 35)" />
        {/* Utensils */}
        <rect x="60" y="20" width="2" height="25" fill="currentColor" opacity="0.7" />
        <rect x="58" y="20" width="1" height="8" fill="currentColor" opacity="0.7" />
        <rect x="63" y="20" width="1" height="8" fill="currentColor" opacity="0.7" />
        <rect x="66" y="20" width="2" height="25" fill="currentColor" opacity="0.7" />
        <ellipse cx="67" cy="22" rx="3" ry="2" fill="currentColor" opacity="0.7" />
      </svg>
    </div>
  );
}

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div ref={ref} className="min-h-screen restaurant-pattern">
      <section className="bg-background/80 backdrop-blur-sm min-h-screen flex flex-col items-center justify-center text-center px-6">
        <div className="max-w-md mx-auto">
          <FoodIcon />

          <div className="space-y-3 mb-8">
            <h1 className="text-4xl md:text-5xl font-bold text-foreground animate-pulse-warm">
              🍕 FoodieBot 🍔
            </h1>
            <p className="text-lg text-foreground/80 font-medium">
              Your AI Food Ordering Assistant
            </p>
            <p className="text-muted-foreground max-w-prose leading-6 text-sm">
              Just tell me what you're craving and I'll help you order delicious food! 
              Try saying "I want pizza" or "What's good for dinner?"
            </p>
          </div>

          <div className="bg-card/50 backdrop-blur-sm rounded-2xl p-6 border border-border/50 shadow-lg mb-6">
            <div className="flex items-center justify-center space-x-4 text-sm text-muted-foreground mb-4">
              <span className="flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></span>
                Voice Enabled
              </span>
              <span className="flex items-center">
                <span className="w-2 h-2 bg-blue-500 rounded-full mr-2 animate-pulse"></span>
                Real-time Ordering
              </span>
            </div>
            
            <Button 
              variant="primary" 
              size="lg" 
              onClick={onStartCall} 
              className="w-full font-semibold text-lg py-4 food-gradient border-0 hover:scale-105 transition-transform duration-200 shadow-lg"
            >
              🎤 {startButtonText}
            </Button>
          </div>

          <div className="grid grid-cols-2 gap-4 text-xs text-muted-foreground">
            <div className="text-center">
              <div className="text-2xl mb-1">🍟</div>
              <div>Fast Food</div>
            </div>
            <div className="text-center">
              <div className="text-2xl mb-1">🍜</div>
              <div>Asian Cuisine</div>
            </div>
          </div>
        </div>
      </section>

      <div className="fixed bottom-5 left-0 flex w-full items-center justify-center px-4">
        <div className="bg-card/80 backdrop-blur-sm rounded-lg px-4 py-2 border border-border/50">
          <p className="text-muted-foreground text-xs leading-5 font-normal text-center max-w-md">
            Powered by AI voice technology • Try saying "Order me a pizza" to get started
          </p>
        </div>
      </div>
    </div>
  );
};
