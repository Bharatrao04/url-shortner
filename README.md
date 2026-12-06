# URL Shortener

A web app that turns long links into short ones, with custom aliases and click analytics.

**Live demo:** https://rao-url-shortner.onrender.com
(Hosted on a free plan, so the first load may take up to 50 seconds.)

## Features
- Shorten any URL, with an optional custom alias
- Redirects to the original link and counts every click
- Stats page for each link (clicks, creation time)
- Input validation for URLs and aliases

## Tech stack
Python, Flask, SQLAlchemy, PostgreSQL (Neon), Render

## How it works
Each link gets a unique ID in the database, which is converted to a short code using Base62 encoding.