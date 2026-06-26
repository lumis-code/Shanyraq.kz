from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth.utils import get_current_user
from ..database import get_db
from ..models import Comment, Shanyrak, User
from ..schemas import CommentCreate, CommentOut, CommentsList, ShanyrakCreate, ShanyrakOut, ShanyrakUpdate

router = APIRouter(prefix="/shanyraks", tags=["shanyraks"])


@router.post("/", response_model=dict, status_code=status.HTTP_200_OK)
def create_shanyrak(
    shanyrak_data: ShanyrakCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    shanyrak = Shanyrak(
        type=shanyrak_data.type,
        price=shanyrak_data.price,
        address=shanyrak_data.address,
        area=shanyrak_data.area,
        rooms_count=shanyrak_data.rooms_count,
        description=shanyrak_data.description,
        user_id=current_user.id,
    )
    db.add(shanyrak)
    db.commit()
    db.refresh(shanyrak)
    return {"id": shanyrak.id}


@router.get("/{shanyrak_id}", response_model=ShanyrakOut)
def get_shanyrak(
    shanyrak_id: int,
    db: Session = Depends(get_db),
) -> ShanyrakOut:
    shanyrak = db.query(Shanyrak).filter(Shanyrak.id == shanyrak_id).first()
    if not shanyrak:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shanyrak not found")

    total_comments = db.query(func.count(Comment.id)).filter(Comment.shanyrak_id == shanyrak.id).scalar() or 0
    return ShanyrakOut(
        id=shanyrak.id,
        type=shanyrak.type,
        price=shanyrak.price,
        address=shanyrak.address,
        area=shanyrak.area,
        rooms_count=shanyrak.rooms_count,
        description=shanyrak.description,
        user_id=shanyrak.user_id,
        total_comments=total_comments,
    )


@router.patch("/{shanyrak_id}")
def update_shanyrak(
    shanyrak_id: int,
    shanyrak_update: ShanyrakUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    shanyrak = db.query(Shanyrak).filter(Shanyrak.id == shanyrak_id).first()
    if not shanyrak:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shanyrak not found")
    if shanyrak.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    update_data = shanyrak_update.dict(exclude_unset=True) if hasattr(shanyrak_update, "dict") else shanyrak_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(shanyrak, field, value)

    db.commit()
    db.refresh(shanyrak)
    return {"message": "updated"}


@router.delete("/{shanyrak_id}")
def delete_shanyrak(
    shanyrak_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    shanyrak = db.query(Shanyrak).filter(Shanyrak.id == shanyrak_id).first()
    if not shanyrak:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shanyrak not found")
    if shanyrak.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    db.delete(shanyrak)
    db.commit()
    return {"message": "deleted"}


@router.post("/{shanyrak_id}/comments", response_model=dict, status_code=status.HTTP_200_OK)
def create_comment(
    shanyrak_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    shanyrak = db.query(Shanyrak).filter(Shanyrak.id == shanyrak_id).first()
    if not shanyrak:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shanyrak not found")

    comment = Comment(content=comment_data.content, author_id=current_user.id, shanyrak_id=shanyrak.id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return {"id": comment.id}


@router.get("/{shanyrak_id}/comments", response_model=CommentsList)
def list_comments(shanyrak_id: int, db: Session = Depends(get_db)) -> CommentsList:
    shanyrak = db.query(Shanyrak).filter(Shanyrak.id == shanyrak_id).first()
    if not shanyrak:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shanyrak not found")

    comments = db.query(Comment).filter(Comment.shanyrak_id == shanyrak_id).order_by(Comment.created_at.asc()).all()
    return {
        "comments": [
            {
                "id": comment.id,
                "content": comment.content,
                "created_at": comment.created_at,
                "author_id": comment.author_id,
            }
            for comment in comments
        ]
    }


@router.patch("/{shanyrak_id}/comments/{comment_id}")
def update_comment(
    shanyrak_id: int,
    comment_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    comment = db.query(Comment).filter(Comment.id == comment_id, Comment.shanyrak_id == shanyrak_id).first()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    comment.content = comment_data.content
    db.commit()
    db.refresh(comment)
    return {"message": "updated"}


@router.delete("/{shanyrak_id}/comments/{comment_id}")
def delete_comment(
    shanyrak_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    comment = db.query(Comment).filter(Comment.id == comment_id, Comment.shanyrak_id == shanyrak_id).first()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    db.delete(comment)
    db.commit()
    return {"message": "deleted"}
