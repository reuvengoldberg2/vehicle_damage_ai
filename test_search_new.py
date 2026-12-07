from app.search import cosine_similarity


def test_identical_vectors():
    a=[1.0,2.0,3.0]
    result =  cosine_similarity(a,a)

    assert abs(result -1.0)<0.000001


def test_opposite_vectors():
    a=[1.0,0.0]
    b=[-1.0,0.0]

    result = cosine_similarity(a,b)


    assert abs(result - (-1.0) ) < 0.000001

def  test_zero_vector():
    a=[0.0,0.0]
    b=[1.0,2.0]

    result = cosine_similarity(a,b)

    assert result == 0.0
