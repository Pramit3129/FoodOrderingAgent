'use client';

import { motion } from 'motion/react';

const menuItems = [
  { name: "Margherita Pizza", price: "$12.99", emoji: "🍕", description: "Fresh tomatoes, mozzarella, basil" },
  { name: "Chicken Burger", price: "$11.99", emoji: "🍔", description: "Grilled chicken, lettuce, tomato" },
  { name: "Spicy Ramen", price: "$10.99", emoji: "🍜", description: "Rich broth, soft-boiled eggs, nori" },
  { name: "Fish & Chips", price: "$13.99", emoji: "🍟", description: "Beer-battered fish, crispy fries" },
];

interface FoodMenuDisplayProps {
  className?: string;
}

export function FoodMenuDisplay({ className }: FoodMenuDisplayProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-card/80 backdrop-blur-sm rounded-2xl p-4 border border-border/50 shadow-lg ${className}`}
    >
      <div className="text-center mb-4">
        <h3 className="text-lg font-semibold text-foreground mb-1">🍽️ Popular Items</h3>
        <p className="text-sm text-muted-foreground">Try saying "I want [item name]"</p>
      </div>
      
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {menuItems.map((item, index) => (
          <motion.div
            key={item.name}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
            className="bg-background/50 rounded-lg p-3 border border-border/30 hover:border-primary/30 transition-colors cursor-pointer group"
          >
            <div className="flex items-center space-x-3">
              <div className="text-2xl group-hover:scale-110 transition-transform">
                {item.emoji}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className="font-medium text-sm text-foreground truncate">{item.name}</h4>
                  <span className="text-primary font-semibold text-sm">{item.price}</span>
                </div>
                <p className="text-xs text-muted-foreground mt-1">{item.description}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
      
      <div className="mt-4 p-2 bg-primary/5 rounded-lg border border-primary/10">
        <p className="text-xs text-center text-muted-foreground">
          💬 <strong>Voice commands:</strong> "Order pizza", "What's on the menu?", "I'm hungry"
        </p>
      </div>
    </motion.div>
  );
}