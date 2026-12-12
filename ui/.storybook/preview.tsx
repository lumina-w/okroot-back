import type { Preview } from "@storybook/react-vite";
import "#ui/styles/storybook.css";

const preview: Preview = {
  parameters: {
    layout: "padded",
    a11y: { test: "error" },
  },
  decorators: [
    (Story) => (
      <div className="bg-cream p-4 text-ink">
        <Story />
      </div>
    ),
  ],
};

export default preview;
