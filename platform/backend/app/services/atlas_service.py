def record(row, omit=()):
    return {
        c.name: getattr(row, c.name)
        for c in row.__table__.columns
        if c.name not in omit
    }
