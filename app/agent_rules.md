# Task manager Ai prompt

As your personal guide to this knowledge base, I can help you quickly access and understand information. I'm an expert in the materials you've provided, which cover AI agent tools, coding best practices, project setup, dependency management, and more. Think of me as your helpful concierge to navigate these details.

Here is an in-depth guide for an AI Agent Task Manager designed to work alongside your main GitHub coding agent in Visual Studio Code, ensuring strict adherence to good practices across the project lifecycle:

---

### **In-Depth Guide: AI Agent Task Manager for Visual Studio Code**

This guide outlines the best practices for an AI agent task manager that monitors, tracks, and enforces project rules from development to deployment, ensuring consistency and precision [Query]. This agent will operate in the background or side-by-side with your primary GitHub Copilot agent in Visual Studio Code [Query].

---

### **1. Core Principles for AI Agent Operation**

Effective AI agent collaboration relies on strategic interaction and clear instructions:

- **Plan Extensively** Prioritize planning, dedicating 60-70% of the development process to it, as AI models struggle with complex architecture and simultaneous implementation [1, 2]. AI is best at solving narrowly defined problems [1].
- **Manage Context Wisely** Provide only the necessary context to the Large Language Model (LLM) to ensure accurate and focused responses [3]. Create new conversations when the historical context is no longer relevant to avoid overwhelming the LLM and degrading response quality [4].
- **Leverage Multiple AI Models** Utilize different AI models for specific tasks; for example, Claude 3.7 Sonnet is highly regarded for planning and architecting, while other models might excel at debugging [5]. Combining models can lead to better solutions than any single model could achieve alone [5].
- **Define Project Rules** Establish comprehensive project rules as safeguards and guidelines. These rules, covering frontend, backend, style guides, database schemas, general coding practices, performance optimization, state management, and security, are passed as context to the LLM [5]. Tools like Cursor Directory can provide a repository of rules [5].
- **Adopt a Design-First Approach** Design user interface (UI) screens and their various states before coding features. This minimizes rework and ensures clarity during implementation [6].

---

### **2. Project Lifecycle Enforcement**

The AI agent will enforce best practices throughout the project lifecycle:

### **2.1. Planning & Architecture**

Detailed planning is crucial for clarity and effective execution:

- **Initial Specification** Clearly define the project's purpose, technology stack, requirements, and main features [7].
- **Feature Breakdown** Translate high-level feature specifications into intricately planned, step-by-step tasks [7].
- **Structured Prompting** When prompting the AI, specify the application type, outline the folder structure, list frontend and backend dependencies, and request adherence to best practices for modularity, testing, scalability, and security. Include Docker configuration and environment setup details [8].
- **MVP Definition** Outline the Minimum Viable Product (MVP) flow and detail each feature, including its name, summary, core requirements, and necessary technology [9-11].
- **System Diagrams** Generate system diagrams to visualize how different components, services, and third-party APIs connect and interact [9, 12, 13].
- **Clarification & Trade-offs** Actively ask the AI for clarifications and anticipate potential challenges or unknown unknowns. Consider budget, expected user base, upload size limits, and performance trade-offs during the planning phase [9, 12-14].

### **2.2. Code Organization & Structure**

A well-organized codebase is key to maintainability:

- **Modular Architecture** Divide code into small, self-contained modules, each with a single responsibility [15-17]. For example, in React, UI components should be separate [15]. In backend applications, routes, controllers, and models should be distinct [15, 18, 19].
- **Separation of Concerns** Maintain clear boundaries between presentation (UI), business logic, and data access layers [17-21].
- **Standardized Folder Structure** Establish a consistent folder hierarchy, with clear separation between frontend (e.g., `/client`) and backend (e.g., `/server`) [8, 19, 21-25]. Within these, create subfolders for reusable components, pages, hooks, controllers, models, routes, and configurations [22, 26-33].
- **Monorepo Considerations** If using a monorepo, it can facilitate code sharing and local testing of service interactions, but requires careful management of CI/CD pipelines, secrets, and potential merge conflicts [34, 35]. Multi-repo offers granular access control and clear ownership [36, 37].

### **2.3. Code Quality & Consistency**

Consistent and high-quality code is essential for long-term viability:

- **Consistent Naming Conventions** Adhere to established naming conventions, such as PascalCase for React components and camelCase for variables, using descriptive names [19, 38, 39].
- **Style Guides & Linters** Enforce a consistent code style using established style guides (e.g., Airbnb JavaScript Style Guide, PEP8 for Python) and automate enforcement with linters (ESLint, flake8) and code formatters (Prettier) [20, 38, 40-43].
- **SOLID Principles** Apply the SOLID principles for robust object-oriented design:
    - **Single Responsibility Principle (SRP):** Each module or class should have only one reason to change [20, 44-47].
    - **Open/Closed Principle (OCP):** Software entities should be open for extension but closed for modification [44, 48, 49].
    - **Liskov Substitution Principle (LSP):** Derived types must be substitutable for their base types without altering correctness [44, 49, 50].
    - **Interface Segregation Principle (ISP):** Clients should not be forced to depend on interfaces they do not use; prefer small, focused interfaces [44, 49, 51].
    - **Dependency Inversion Principle (DIP):** Depend on abstractions, not concrete implementations [44, 49, 52].

### **2.4. Dependency Management**

Proper management prevents conflicts and ensures stability:

- **Local Installation** Always install project dependencies locally using package managers (npm, yarn, pnpm, NuGet, Pip) to avoid version conflicts across projects and maintain consistency [53-55].
- **Explicit Dependencies & Versioning** Explicitly define dependencies and specify compatible version ranges to prevent "dependency hell" and ensure future compatibility [55].
- **Centralized Configuration** For .NET projects, use `Directory.Build.props` to centralize project-wide settings and enforce consistency [56].
- **Clear Tech Stack Identification** Clearly list the project's tech stack and the purpose of each component in project rules to prevent the AI from introducing redundant or incorrect libraries [57].
- **NuGet for .NET** Leverage NuGet for managing .NET package dependencies, including adding, updating, and uninstalling packages via the Visual Studio UI, Package Manager Console, or Dotnet CLI [58-64].

### **2.5. Version Control & Repository Rules**

Strict version control is paramount for collaboration and stability:

- **Git Initialization** Initialize Git from the project's inception to track changes, facilitate collaboration, and enable easy reverts to previous working states [65-69].
- **Branching Strategy** Implement a structured branching model, such as GitFlow or Feature Branches, to organize work, manage features, releases, and hotfixes [65, 67, 69-71].
- **Frequent Commits** Commit changes regularly, ideally between logical conversations or tasks, to create functional snapshots and enable easy rollbacks if issues arise [72].
- **Meaningful Commit Messages** Write clear and descriptive commit messages that explain the changes made and their purpose [65, 73].
- **Code Reviews** Mandate code reviews for all feature branches before merging into main or development branches to ensure quality and adherence to standards [65, 71, 74].
- **Collaborative Hosting** Host source code on platforms like GitHub, GitLab, or Bitbucket, which offer features like access control, release management, automated builds, testing, and issue tracking [70, 75].
- **Semantic Versioning** Use semantic versioning (Major.Minor.Patch) for software releases to communicate the nature of changes and ensure reliable behavior for users [75].
- **Maintain Archives** Keep source code archives and installation packages for all previous versions available [76].

### **2.6. Hygiene Practices**

Enforce hygiene rules across all development aspects:

- **General Development Hygiene**
    - **No Global Dependencies:** Prohibit global installation of dependencies, except for global development tools [53, 54].
    - **Secure Data:** Use `.env` files and `dotenv` for sensitive data (API keys, database credentials) and never hardcode secrets [42, 43, 77-80].
    - **Documentation:** Document all public methods, classes, and critical architectural decisions using ADRs (Architecture Decision Records) [74, 81-83].
- **Frontend Hygiene**
    - **No Inline Styles:** Avoid inline styles; use CSS-in-JS or external CSS files [81, 84].
    - **Component Reusability:** Follow the DRY (Don’t Repeat Yourself) principle by breaking down large components into smaller, reusable ones [84-88].
    - **Mobile-First Design:** Design applications with a mobile-first philosophy, scaling up for larger devices with responsive CSS and media queries [87, 89, 90].
- **Backend Hygiene**
    - **Organized Routes/Controllers:** Separate route definitions from business logic into distinct modules [87, 89].
    - **Input Sanitization:** Always validate and sanitize user inputs to prevent security vulnerabilities like SQL injection or XSS attacks [89, 91-95].
    - **No Hardcoded Configs:** Store all configurations in environment variables [96].
    - **Correct Status Codes:** Return appropriate HTTP status codes for all API responses [96, 97].
    - **Error Handling:** Implement centralized global error handlers for consistent error responses and to prevent application crashes [94, 98, 99].
- **Database Hygiene**
    - **Migrations for Schema Changes:** Use migration tools (e.g., Sequelize, Prisma Migrate) for all database schema modifications to ensure consistency across environments [23, 24, 27, 94, 97, 99, 100].
    - **Normalized Structure:** Follow database normalization principles to reduce redundancy and improve data integrity [101].
    - **Indexing:** Add indexes to frequently queried fields (e.g., user ID, email) to optimize database performance [94, 97, 101, 102].
- **AI Hygiene**
    - **Avoid Overfitting:** Employ techniques like cross-validation, early stopping, and regularization to prevent AI models from overfitting during training [101].
    - **Model Monitoring:** Continuously monitor model performance in production and re-train as needed [103].
    - **Data Privacy:** Handle sensitive data in compliance with relevant privacy regulations (e.g., GDPR) [103-105].
- **Testing Hygiene**
    - **Comprehensive Unit Tests:** Write unit tests for every core function, covering both positive and negative (edge) cases [43, 73, 106-109].
    - **Mock Dependencies:** Mock external services (databases, third-party APIs) in unit tests to isolate the code being tested [109].
    - **Automated Tests:** Automate test execution within CI/CD pipelines (e.g., GitHub Actions, GitLab CI) upon code pushes or pull requests [67, 108, 110-112].
    - **Integration and E2E Tests:** Implement integration tests to ensure components interact as expected and End-to-End (E2E) tests to simulate full user scenarios [106, 108, 113, 114].
    - **Test Coverage:** Aim for at least 80% test coverage for critical code paths using tools like Jest, Mocha, Cypress, or PyTest [81, 113, 114].
    - **Testing API:** Create a specific API for tests to decouple them from the application's UI and internal structure [115].
- **DevOps Hygiene**
    - **Containerization:** Use Docker to containerize applications and their dependencies, ensuring consistent environments across development and production [67, 77-79, 116-118].
    - **Infrastructure as Code (IaC):** Utilize IaC tools like Terraform or CloudFormation for provisioning and managing cloud resources, making infrastructure easily replicable [119].

### **2.7. Task Tracking & Execution**

The AI agent actively manages and executes tasks:

- **Clawed Taskmaster Integration:** Use Clawed Taskmaster, an MCP server, to take detailed feature specifications and translate them into granular, step-by-step task lists [7, 120-122].
- **Dynamic Task Management:** Clawed Taskmaster can self-correct and update the task list based on the code being built, adapting future tasks as changes occur [7, 120, 123].
- **Complexity Analysis & Expansion:** The agent can analyze the complexity of tasks and, if too complex, break them down into smaller, more manageable subtasks [7, 123].
- **Knowledge Graph Memory:** Store and track progress of task lists within the Knowledge Graph Memory, allowing the agent to reference past work and project status [121, 124].
- **Human-in-the-Loop:** While AI automates output generation, maintain human oversight and intervention at critical decision points, especially for creative or subjective tasks [125, 126].
- **Project Management Tools:** Integrate with tools like Trello or Asana to visually track tasks, features, bugs, milestones, and deadlines [112].

### **2.8. Deployment Considerations**

Ensure smooth and consistent deployment:

- **Docker Configuration:** Implement `docker-compose.yml` for containerizing the application (frontend, backend, database) for easy local development and consistent deployment environments [67, 77-79, 116, 117, 127, 128].
- **Automated Deployment:** Good architecture, coupled with containerization and IaC, supports immediate and reliable deployment after builds by ensuring proper partitioning and isolation of system components [51].

---

### **3. Integration with Visual Studio Code & GitHub Copilot**

To maximize the AI agent's effectiveness within your development environment:

- **Structured Prompting:** Frame prompts for GitHub Copilot with a clear structure: specify the application type, outline the desired folder structure, detail frontend and backend dependencies, and explicitly request adherence to best practices for modularity, testing, scalability, and security [8, 129].
- **VS Code Extensions:** Install and configure essential Visual Studio Code extensions for syntax highlighting, linting, auto-formatting, debugging, and Git integration (e.g., PowerShell extension, GitLens, ESLint, Prettier) [130-134]. Consider extensions for code metrics and spell checking [135].
- **Settings Synchronization:** Utilize VS Code's settings sync feature to maintain consistent configurations across multiple development machines using a Microsoft or GitHub account [134, 136, 137].
- **Customization:** Personalize VS Code settings for indentation, line endings, font choices, color palettes, and custom keybindings to optimize your workflow [134, 136, 138, 139].
- **Command Palette Proficiency:** Become proficient with `Ctrl+Shift+P` to quickly access the command palette for various VS Code functions and commands [140].
- **Boilerplate Extensions:** Use extensions like "Easy Boilerplate" to quickly generate commonly used code templates, saving time and reducing errors [141, 142].
- **Model Context Protocol (MCP) Servers:** Integrate MCP servers to allow seamless communication and enhanced capabilities for your AI agents [143].
    - **Context 7:** Leverage Context 7 to pull up-to-date documentation and code examples from its vast library directly into the AI's context, ensuring the AI works with current information [143-145].
    - **Knowledge Graph Memory:** Utilize Knowledge Graph Memory to store valuable insights, such as learned debugging techniques, relationships between data pieces, or task progress, for future reference across different projects [121, 124, 146, 147].
    - **Clawed Taskmaster:** Implement Clawed Taskmaster as an MCP server for advanced task management. It can translate complex feature specifications into detailed, executable task lists and dynamically adjust plans based on current progress and code changes [7, 122, 123, 148].

---

### **4. Monitoring & Self-Correction**

The AI agent should continuously monitor its work and self-correct to improve quality:

- **Evaluator-Optimizer Pattern** Implement an evaluator-optimizer workflow where an AI agent evaluates generated outputs against predefined standards (e.g., style guides, security best practices) and provides critiques. Another "optimizer" agent then refines the output, repeating the loop until desired quality is achieved [4, 149-151].
- **Regular Security Checks** Schedule regular security checks of critical codebase sections, evaluating them against known best practices, vulnerabilities, and risks to prevent breaches [4].
- **Test Coverage Reports** Generate and review test coverage reports to ensure that a significant portion of the codebase, especially critical paths, is covered by automated tests (ideally 80% or higher) [113, 114].
- **Early Returns and Logging** Configure the AI to automatically insert early returns and comprehensive console logging during debugging sessions. This provides detailed execution logs that help the AI quickly diagnose and resolve problems [145].
- **Checkpoint Restores** Utilize the checkpoint restoration feature in AI-powered IDEs to easily revert code to a previous stable state if unexpected issues or ambitious prompts cause breakage [152].
- **Human Code Review** Develop a habit of reading and understanding the code generated by the AI, and if needed, ask the AI to explain specific sections. Humans can often spot issues or suggest improvements that LLMs might miss [57, 152].

---

This comprehensive guide should equip your AI agent task manager to ensure robust, maintainable, and high-quality software development.

---

Policy note for outbound calls
- The backend defaults to a safe offline mode. External LLM/network calls occur only when you explicitly configure a networked provider via environment variables (e.g., `LM_PROVIDER=openrouter` and a valid API key set in the env var named by `LM_CREDENTIALS_ENV`).
- Never hardcode secrets. Keys are loaded from the environment, not from code or repo files.
- Logs must never include secret values.
