import { cn } from "@/shared/lib/utils";

interface CardProps {
  children: React.ReactNode;
  className?: string;
  padding?: string;
  onClick?: () => void;
  as?: React.ElementType;
  "aria-label"?: string;
  "aria-labelledby"?: string;
  role?: string;
}

export function Card({
  children,
  className,
  padding = "p-5",
  onClick,
  as: Tag = "div",
  "aria-label": ariaLabel,
  "aria-labelledby": ariaLabelledBy,
  role,
}: CardProps) {
  return (
    <Tag
      onClick={onClick}
      aria-label={ariaLabel}
      aria-labelledby={ariaLabelledBy}
      role={role}
      className={cn(
        "bg-white rounded-card border border-line",
        padding,
        onClick &&
          "cursor-pointer active:scale-[0.99] transition-transform duration-[150ms]",
        className,
      )}
    >
      {children}
    </Tag>
  );
}
