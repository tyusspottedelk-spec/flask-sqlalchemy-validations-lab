from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
db = SQLAlchemy()

class Author(db.Model):
    __tablename__ = 'authors'
    
    id = db.Column(db.Integer, primary_key=True)
    name= db.Column(db.String, unique=True, nullable=False)
    phone_number = db.Column(db.String)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, onupdate=db.func.now())

    @validates('name')
    def validate_name(self, key, name):
        if not name or not name.strip():
            raise ValueError('Author name is required.')

        if any(
            author is not self and author.name == name
            for author in db.session.new
            if isinstance(author, Author)
        ):
            raise ValueError('Author name must be unique.')

        # Check persisted authors here so duplicates fail on assignment, not only at commit.
        with db.session.no_autoflush:
            duplicate = db.session.query(Author).filter(
                Author.name == name,
                Author.id != self.id if self.id is not None else True,
            ).first()
        if duplicate:
            raise ValueError('Author name must be unique.')

        return name

    @validates('phone_number')
    def validate_phone_number(self, key, phone_number):
        if phone_number is not None and (
            len(phone_number) != 10 or not phone_number.isdigit()
        ):
            raise ValueError('Phone number must contain exactly ten digits.')

        return phone_number

    def __repr__(self):
        return f'Author(id={self.id}, name={self.name})'

class Post(db.Model):
    __tablename__ = 'posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    content = db.Column(db.String)
    category = db.Column(db.String)
    summary = db.Column(db.String)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, onupdate=db.func.now())

    @validates('content')
    def validate_content(self, key, content):
        if content is None or len(content) < 250:
            raise ValueError('Post content must be at least 250 characters long.')

        return content

    @validates('summary')
    def validate_summary(self, key, summary):
        if summary is not None and len(summary) > 250:
            raise ValueError('Post summary cannot exceed 250 characters.')

        return summary

    @validates('category')
    def validate_category(self, key, category):
        if category is not None and category not in ('Fiction', 'Non-Fiction'):
            raise ValueError('Post category must be Fiction or Non-Fiction.')

        return category

    @validates('title')
    def validate_title(self, key, title):
        clickbait_phrases = ("Won't Believe", 'Secret', 'Top', 'Guess')
        if not title or not any(phrase in title for phrase in clickbait_phrases):
            raise ValueError('Post title must contain a clickbait phrase.')

        return title


    def __repr__(self):
        return f'Post(id={self.id}, title={self.title} content={self.content}, summary={self.summary})'
