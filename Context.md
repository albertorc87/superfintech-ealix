# Tech Challenge
Thank you for taking the time to tackle this tech challenge. It will help us get to know each other better.

## Context
You are the CTO of SuperFintech, developing an innovative payment method for e-commerce called SuperPayment. SuperPayment must:

Appear as a payment option in e-commerce checkouts so shoppers can choose it.
Be simple for e-commerce sites to integrate, enabling sales to secure quick trials.
Adapt easily to varied platforms (Shopify, Prestashop, Magento, custom platforms, etc.).
Increase conversion (reduce checkout abandonment).
Ideal “Buy with SuperPayment” flow:

### Shopper proceeds to e-commerce checkout.
E-commerce shows payment options, including SuperPayment.
Shopper selects SuperPayment.
SuperPayment widget appears with inputs: voucher, code, and a submit button.
Shopper enters voucher and code, then submits.
SuperFintech receives:
E-commerce order ID
Order value
Voucher
Code

### SuperFintech authorizes the order if voucher/code is valid; otherwise denies.
E-commerce shows confirmation or failure accordingly.

### The Challenge
The challenge has two parts: coding and system design.

1) Coding Challenge
Build a demo-able, wireframe-style version of the use case in three parts:

Widget: frontend component embeddable on any website.
Host: basic website embedding the widget.
Back office / voucher server: Django app showing records created via the widget.
Use case to implement:

Host renders an “Open Widget” button.
User clicks the button; widget renders with voucher, code, and submit.
User fills voucher and code, clicks submit.
Widget closes.
Host renders a confirmation message.
Back office shows a new record with timestamp, voucher, and code.

2) Design Challenge
Invent a one-sentence business model for SuperPayment explaining the money flow to profitability. Design a minimal systems architecture for thousands of merchants and hundreds of thousands of voucher uses per day. Make it convincing for CEO, CFO, and COO that these components plus external integrations could achieve €10M MRR.

Specify in detail:

What must be integrated into the e-commerce platform.
Which APIs are required for that integration.
Platforms & frameworks:

What tech to use and what to avoid, and why.
Show solutions with diagrams and/or text explanations.
Evaluation Criteria
We want to see that you:

Solve for business needs.
Scope for scale with appropriate tech for the domain.
Address non-functional requirements (security, cost, maintenance, scalability).
Propose an architecture that can evolve without over- or under-engineering.
Maintain reasonable software development standards.
Considerations
Information is incomplete; pick a reasonable interpretation and proceed.
The solution should be demoable to both tech and non-tech audiences; show it live and walk through the code.
Use AI where it saves time or improves results, but be ready to explain and defend everything in the final solution.
Spend no more than 4 hours; the goal is to learn about you. Rough diagrams and ugly UIs are acceptable if understandable.