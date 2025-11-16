# Relationship Quest Agent: AI-Powered Social Health Companion

## 🎯 Inspiration

As a student juggling coursework, projects, and life, I found myself losing touch with the people who matter most. Work would consume me, and weeks would pass before I realized I hadn't checked in on friends, family, or mentors. 

I realized I would pay money for something that helps me be better to the people I care about—something that ensures I don't let relationships slip away when life gets overwhelming. So I built it.

Young people are already using Locket, BeReal, and other non-consuming social media to stay connected. But these platforms are passive—they show you what's happening, not what you should do. **Relationship Quest Agent is the next evolution: a proactive companion that helps you actively care about others while you're already sharing moments.**

This isn't just a productivity tool. It's a social health intervention—helping combat loneliness and relationship decay by making it effortless to maintain the connections that matter.

## 💡 What It Does

Relationship Quest Agent is an AI-powered personal relationship assistant that transforms how you maintain connections. Think of it as a personal CRM meets social health coach, built for the Locket/BeReal generation.

### Why This Matters: Social Health in the Digital Age

**The Problem**: Loneliness is an epidemic. Research shows that 1 in 3 young adults report feeling lonely, and relationship decay happens silently—we lose touch with people not because we don't care, but because life gets busy and we forget to reach out.

**The Solution**: This isn't just a productivity tool—it's a social health intervention. I built this because I realized I would pay money for something that helps me be better to the people I care about. When work and life consume you, relationships slip away. This AI companion ensures that doesn't happen.

**Social Health Impact**:
- **Prevents Relationship Decay**: Proactively identifies relationships that need attention before they fade
- **Reduces Social Isolation**: Makes it effortless to maintain connections, combating loneliness
- **Improves Mental Health**: Strong social connections are directly linked to better mental health outcomes
- **Builds Better Habits**: Transforms relationship maintenance from a burden into a natural part of daily life

**For Young People**: We're already sharing moments on Locket and BeReal. This adds intelligence and proactivity—helping you actively care while you're already documenting your life. It's the difference between passive connection and active care.

### Core Features

**📸 Locket-Style Memory Capture**
- Snap a photo, record a voice note, or type a quick memory
- AI automatically extracts people, events, birthdays, and important moments
- Human-in-the-loop review ensures accuracy before storing

**🧠 Knowledge Graph Intelligence**
- Stores all your relationships, interactions, and memories in a Neo4j knowledge graph
- Tracks relationship strength, interaction history, and context over time
- Understands the connections between people, events, and your life

**🎯 Proactive Quest Generation**
- AI analyzes your relationships and generates personalized "quests"
- Tells you WHO to reach out to, WHY it matters, and WHAT to say
- Example: "Check in on Alice about her exam next week" or "Follow up with Jason who reviewed your resume"

**💬 Smart Message Coaching**
- Generates personalized message suggestions based on your relationship history
- Considers context, timing, and your unique communication style
- Helps you maintain authentic connections without the mental load

## 🛠️ How We Built It

### Tech Stack
- **Backend**: FastAPI (Python) with async processing
- **AI/ML**: OpenAI GPT-4o (vision, entity extraction), Whisper (voice transcription)
- **Database**: Neo4j knowledge graph for relationship modeling
- **Frontend**: Vanilla JavaScript with modern UI/UX
- **Architecture**: Multi-agent system with specialized AI agents

### Architecture Highlights

**Multi-Agent AI System**
- **Ingestion Agent**: Extracts entities from photos, voice, and text using vision models and NLP
- **Memory Agent**: Stores structured data in knowledge graph with relationship mapping
- **Relationship Analyst**: Computes relationship strength, identifies opportunities
- **Quest Generator**: Ranks and prioritizes relationship maintenance actions
- **Message Coach**: Generates personalized outreach suggestions

**Smart Input Processing**
- **Image → Text**: OpenAI Vision API extracts text and context from screenshots/photos
- **Voice → Text**: Whisper API transcribes voice notes to text
- **Text → Entities**: GPT-4o extracts people, events, tasks, interests, and sentiment
- **Human Review**: Form-based review interface ensures accuracy before storage

**Knowledge Graph Design**
- Models relationships as a graph: Actors, Relationships, Interactions, Memories, Events, Tasks
- Computes relationship strength from interaction history and sentiment
- Tracks temporal patterns for proactive quest generation

## 🎨 Key Features

### 1. Seamless Memory Capture
Just like Locket, but smarter. Capture moments through:
- **Photos**: Screenshot a birthday notification, event invite, or memorable moment
- **Voice**: Quick voice notes when you're on the go
- **Text**: Type a quick note about someone or something

### 2. Intelligent Relationship Tracking
- Automatically tracks who you interact with and when
- Computes relationship strength based on interaction frequency, sentiment, and recency
- Identifies relationships that need attention

### 3. Proactive Quest System
- Generates personalized quests for the next 7-14 days
- Prioritizes based on relationship strength, upcoming events, and time since last interaction
- Provides context: "Why this matters" and "What to say"

### 4. Beautiful, Intuitive UI
- Clean, modern interface for viewing your relationships
- Sort and filter by relationship strength, last interaction, tags
- Visual relationship strength indicators
- People directory with rich metadata

## 🚀 Challenges We Ran Into

1. **Knowledge Graph Design**: Modeling relationships as a graph required careful ontology design to balance flexibility with structure
2. **AI Extraction Accuracy**: Balancing automated extraction with human review to ensure data quality
3. **Quest Prioritization**: Developing algorithms to rank relationship maintenance opportunities meaningfully
4. **Real-time Processing**: Handling image/voice uploads and processing them efficiently

## 🏆 Accomplishments We're Proud Of

- Built a complete end-to-end system in 42 hours
- Created a sophisticated knowledge graph model for relationship tracking
- Implemented multi-agent AI system with specialized agents
- Designed intuitive UI that makes relationship management feel natural
- Achieved high accuracy in entity extraction from diverse input types

## 📚 What We Learned

- Knowledge graphs are powerful for modeling complex relationships
- Human-in-the-loop AI systems balance automation with user control
- Proactive systems require careful algorithm design for meaningful recommendations
- Building for social health requires empathy in both design and implementation

## 🔮 What's Next

- **Mobile App**: Native iOS/Android app for on-the-go relationship management
- **Integration**: Connect with email, calendar, and messaging platforms
- **Social Features**: Optional sharing and group relationship tracking
- **Advanced AI**: More sophisticated relationship analysis and prediction
- **Business Model**: Freemium SaaS for personal and professional use

## 🌟 Impact

### Social Health & Mental Well-being

**Addressing the Loneliness Epidemic**: 
- 1 in 3 young adults report feeling lonely, and relationship decay is a major contributor
- This tool intervenes proactively, preventing relationships from fading before it's too late
- By making relationship maintenance effortless, it removes barriers to social connection

**Mental Health Benefits**:
- Strong social connections are one of the strongest predictors of mental health
- Proactive relationship maintenance reduces anxiety about "losing touch"
- Builds confidence in social interactions through personalized coaching

**Real-World Impact**:
- Helps people maintain relationships during busy periods (school, work, life transitions)
- Prevents the guilt and regret that comes from realizing you haven't reached out in months
- Transforms relationship maintenance from a source of stress into a source of connection

### Personal Motivation

I built this because I would genuinely pay for something that helps me be better to the people I care about. When life gets overwhelming, relationships are often the first thing to slip. This isn't about productivity—it's about being the kind of person who shows up for others, even when everything else is demanding your attention.

### Productivity & Innovation

**Reduces Mental Load**: No more trying to remember who you haven't talked to, when birthdays are, or what you promised to follow up on

**Actionable Intelligence**: Doesn't just store information—tells you what to do and when

**Seamless Integration**: Works with how young people already share (photos, voice, text) rather than requiring new habits

**For the Locket/BeReal Generation**: Builds on familiar patterns while adding proactive care and intelligence

---

## 🎯 Tracks & Prizes

**Primary Track**: Productivity & Innovation

**MLH Prizes**:
- Best Use of AI powered by Reach Capital (social health impact)
- Best Business Potential - S (viable personal CRM business)

---

## 📸 Screenshots & Demo

[Add screenshots of your UI, knowledge graph visualization, quest generation, etc.]

## 🔗 Links

- **GitHub**: [Your GitHub repo]
- **Demo Video**: [Your demo video link]
- **Live Demo**: [If you have one]

## 👥 Team

[Your name/team members]

---

Built with ❤️ at DandyHacks 2025

