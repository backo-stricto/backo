
# Transaction


## Why "Transaction" ?

Because backo cannot do atomic update all the time, due to {doc}`Ref and RefsList <Cardinalities>`, wich can be cross-databases, we need a rollback mechanisme in any case of errors.
This is Transaction.

Transaction are already set up when you use {doc}`Api route <Routing>`. But when you use {doc}`backo programmatically <Coding>`, you have to use transactions by hand.

## Usage

a {py:class}`Backoffice() <backo.backoffice>` object propose the following methods for managing transactions :

| method | description |
|--|--|
| ```transaction_id = start_transaction()``` | start a transaction and return a transaction id |
| ```commit_transaction(transaction_id)``` | close a transaction at the end. Everything finished normally |
| ```rollback_transaction(transaction_id)``` | When an error occure, go back to the previous state of the databases |

```{important}
The *transaction_id* must be passed as an optionnal parameter to every call ( create(), save(), delete()... ) with ```transaction_id=transaction_id```
```


## Example

In this example, `site` is a `Ref` to another collection. We will try to add an object. Normally, it will be divided in two atomics updates :

1. Update of the *users* collection.
2. Update of the *sites* collection (we suppose there is a reverse field `RefsList` to fill)

But the *site _id* is wrong (or the targeted *site* can be deleted between step 1 and 2).

You should do :

```python
transaction_id = backoffice.start_transaction()
try:
   backoffice.users.create(
                {"name": "bebert", "site": "wrongId" } , transaction_id=transaction_id
            )
except Exception:
   backoffice.rollback_transaction(transaction_id)

backoffice.commit_transaction(transaction_id)
```

## API Reference

See {py:class}`Backoffice() <backo.backoffice>` 