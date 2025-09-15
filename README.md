# AI Travel Booking Agent

An intelligent travel assistant that handles natural language requests for flights and hotels, powered by LLMs and real-world travel APIs.

## Features

- Natural language understanding for travel requests
- Flight search via Skyscanner/Amadeus APIs
- Hotel booking via Booking.com/HotelAPI
- Smart ranking of travel options
- Voice input/output support
- Automated booking confirmations
- Secure payment processing
- Email/SMS notifications

## Tech Stack

- **Framework**: FastAPI
- **AI/ML**: LangChain, OpenAI
- **Database**: SQLite/SQLAlchemy
- **Speech Processing**: gTTS, SpeechRecognition
- **APIs**: Skyscanner/Amadeus (flights), Booking.com (hotels)
- **Payments**: Stripe Sandbox
- **Notifications**: SMTP/SendGrid
- **Deployment**: Railway

## Setup

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/yourusername/booking-agent.git
cd booking-agent
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. Run the application:
```bash
uvicorn src.server.app:app --reload
```

### Docker Setup

1. Build and start services:
```bash
docker-compose up --build
```

2. Access the API at `http://localhost:8000`

## Project Structure

```
booking-agent/
├── src/
│   ├── agent/          # Core agent logic and conversation handling
│   ├── clients/        # API client implementations
│   ├── server/         # FastAPI application and endpoints
│   ├── tools/          # Travel-specific tools (flights, hotels, etc.)
│   └── utils/          # Helper functions and schemas
├── tests/              # Test suite
├── requirements.txt    # Project dependencies
├── Dockerfile         # Container configuration
├── docker-compose.yml # Local development services
├── railway.toml      # Railway deployment config
└── README.md          # Project documentation
```

## Usage Examples

```python
# Example 1: Book a flight and hotel
"Book me a flight from Delhi to Dubai on 20th Sept and a 3-star hotel near Burj Khalifa."

# Example 2: Find budget flights
"Find the cheapest flight from Mumbai to Bangkok next week."

# Example 3: Search hotels with criteria
"Show me budget hotels in Goa for 15th July to 18th July under $50 per night."
```

## Development

- Run tests: `pytest`
- Format code: `black .`
- Lint code: `ruff check .`
- Type checking: `mypy .`

## Deployment

### Railway Deployment

1. Install Railway CLI:
```bash
npm i -g @railway/cli
```

2. Login and deploy:
```bash
railway login
railway link  # Link to your Railway project
railway up    # Deploy the application
```

### CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment:

- Runs tests and linting on pull requests
- Automatically deploys to Railway on merges to main
- Ensures code quality and consistent style

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.


