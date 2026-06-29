import pandas as pd
import os

def generate_dataset():
    # Curated set of spam and ham emails
    data = []

    # --- HAM EMAILS (Not Spam) ---
    ham_emails = [
        # Meeting / Calendar
        "Hi John, are you available for a quick sync today at 2 PM to discuss the new feature design? Let me know.",
        "Subject: Weekly Project Status Meeting. Hi Team, please find attached the agenda for tomorrow's weekly sync. Looking forward to your updates.",
        "Hi Sarah, I've scheduled the candidate interview for Thursday at 10 AM. I will send over the resume shortly.",
        "Hi, let's reschedule our coffee chat to Friday morning. Let me know if that works for you.",
        "Project kick-off meeting is set for next Monday at 9:00 AM in Conference Room B. Please review the slides beforehand.",
        "Hi team, just a reminder that our monthly retrospect is scheduled for this afternoon at 4 PM.",
        
        # Work Tasks / Updates
        "Subject: Q2 Financial Report Draft. Hi Mark, I have uploaded the draft of the financial report to the shared drive. Please review the numbers.",
        "Hey team, here is the updated codebase documentation. Let me know if you see any gaps or errors.",
        "Hi David, thanks for the feedback on the pull request. I have addressed the comments and pushed the updates.",
        "Subject: Re: Code Review. I took a look at the refactoring you did. Looks clean, just make sure to add unit tests.",
        "Hi Alice, could you please send me the contact information for the client representative we met yesterday?",
        "Attached is the slide deck for the Q3 planning meeting. Please let me know if you have any suggestions for improvement.",
        "The server migration is scheduled for tonight at 11:00 PM. We expect around 15 minutes of downtime.",
        "Hi team, we have resolved the production bug in the payment gateway. The service is back to normal.",
        "Hey, can you help me review this draft email before I send it to the client? Thanks!",
        
        # Personal
        "Hey! Are we still on for dinner tonight at 7? Let me know, I need to make a reservation.",
        "Happy Birthday, Sarah! Hope you have a wonderful day and a great year ahead!",
        "Hey, I found those hiking boots we were talking about on sale. Let me know if you want the link.",
        "Hi Mom, I will be visiting this weekend. I should arrive around Saturday noon. Can't wait to see you!",
        "Hey, do you want to play tennis this Saturday? The weather looks perfect.",
        "Hi mate, just wanted to check how your new job is going. Let's catch up sometime next week.",
        
        # Transactional / Informational
        "Subject: Order Confirmation #12948. Thank you for your purchase. Your order has been received and is being processed. We will email you when it ships.",
        "Subject: Invoice for June Services. Hi, please find the invoice for consulting services rendered in June. Let me know if you need any adjustments.",
        "Your subscription to Tech Stream has been successfully renewed. Your next billing date is July 26, 2026.",
        "Subject: Flight Check-in Reminder. This is a reminder that check-in is now open for your flight from JFK to LAX. Safe travels!",
        "Subject: Welcome to DevCommunity! Thank you for joining our community. Here are a few resources to help you get started with Python.",
        "Your package from Amazon is out for delivery today. It is expected to arrive by 8:00 PM.",
        "Subject: Password Changed Successfully. The password for your account was recently changed. If you did not make this change, please contact support immediately."
    ]

    # Let's add more ham variations to have about 50 ham emails
    more_ham = [
        "Hi Tom, can you send over the latest mockups for the landing page? The developers are ready to start coding.",
        "Subject: Notes from Client Call. Hi team, here are the key takeaways from today's call with the logistics client.",
        "Hi all, please note that the office will be closed on Friday for the public holiday. Have a great long weekend!",
        "Hey, did you leave your charger in the conference room after the demo? I found one left on the table.",
        "Subject: Weekly Newsletter. Here is your weekly digest of data science articles, tutorials, and community projects.",
        "Hi Jane, the bug you reported on the login screen has been fixed. Please verify on staging when you have a moment.",
        "Hey, are you going to the tech conference next month? I'm thinking of registering this week.",
        "Subject: Expense Report Approved. Your expense report for the business trip to Chicago has been approved. Reimbursement will be processed soon.",
        "Hi, I noticed a typo on slide 5 of the presentation. It should be 'revenue' instead of 'revenu'. Just letting you know.",
        "Hey, thanks for organizing the team lunch yesterday. The pizza was amazing!",
        "Subject: System Maintenance Notice. The database will undergo scheduled maintenance this Sunday from 2 AM to 4 AM. Expect brief interruptions.",
        "Hi, could you please sign the NDA and email it back to us by end of day? Thank you.",
        "Hey, let's meet in the lobby at 12:30 for lunch.",
        "Subject: Interview Feedback. Hi recruiting team, I have entered my feedback for the candidate we interviewed today.",
        "Hi, your library books are due in 3 days. Please renew or return them to avoid fines.",
        "Hey, did you get a chance to look at the budget proposal I sent yesterday? We need to submit it by Friday.",
        "Subject: GitHub: New Issue Assigned. You have been assigned to issue #425: 'Fix mobile responsive layout for header'.",
        "Hi John, I will be working from home today. Feel free to ping me on Slack if you need anything.",
        "Subject: Welcome to the team! Everyone, please join me in welcoming Michael to the engineering team as our new frontend developer.",
        "Hi, can you verify if my signature on the contract is correct? Thanks.",
        "Hey, are we still meeting at the gym after work? Let me know.",
        "Subject: Ticket Update. Your support ticket #9382 has been updated. The technical team is investigating the API timeout issue.",
        "Hi, just confirming that we received your deposit for the apartment rental. Welcome to your new home!"
    ]
    ham_emails.extend(more_ham)

    # --- SPAM EMAILS (Spam) ---
    spam_emails = [
        # Phishing
        "Subject: SECURITY ALERT: Your account has been suspended! Dear customer, we detected suspicious activity on your bank account. Please click here to verify your identity immediately or your account will be permanently closed.",
        "Subject: Update Your Paypal Account Details. We noticed a login attempt from an unrecognized device. Please log in through this link to secure your account: http://paypal-secure-update-web.com",
        "Subject: Urgent: Verify your email password. Your email mailbox has exceeded its storage quota. Click here to upgrade your storage for free, otherwise your account will be disabled in 24 hours.",
        "Subject: Netflix Account Blocked. Your subscription payment failed. Update your credit card details immediately at http://netflix-billing-alert.com to continue watching your favorite shows.",
        "Subject: Urgent Notice: IRS Tax Refund Pending! You have an outstanding tax refund of $1,420.50 waiting to be claimed. Click here to submit your bank details for direct deposit.",
        
        # Financial Scams / Wealth / Crypto
        "Subject: Dear Beneficiary, You have won $10,500,000.00! I am writing to inform you that your inheritance fund has been approved for transfer. Please contact our agent with your personal details to claim your funds.",
        "Subject: Earn $500 to $1000 daily from home! No experience required. Work only 2 hours a day. Click this link to get started now and double your income within a week!",
        "Subject: Guaranteed Return on Bitcoin! Get 200% profit in 24 hours. Sign up for our automated trading bot now and watch your money grow. Limited spots available!",
        "Subject: Mega Millions Lottery Winner! Congratulations, your email address was selected as the winner of $1,000,000 in our promotional draws. Reply with your details to claim.",
        "Subject: Low interest rates guaranteed! Get approved for a personal loan of up to $50,000 with no credit checks. Apply now at http://easy-cash-loans-fast.com",
        "Subject: Hidden Cash System Exposed! Learn how normal people are making thousands of dollars a week online using this simple secret loophole. Act fast!",
        
        # Products / Sales / Marketing / Pharma
        "Subject: Buy Cheap Viagra Online! 100mg pills starting at only $0.99. No prescription required. Discrete worldwide shipping. Click here to purchase now!",
        "Subject: Melt away fat while you sleep! The revolutionary new weight loss pill that doctors don't want you to know about. 100% natural, results guaranteed in 10 days!",
        "Subject: Best Replica Watches! Rolex, Omega, Breitling at 90% discount. High quality, free shipping, satisfaction guaranteed. Click here to browse our catalog.",
        "Subject: Exclusive Discount: Save 80% on all designer bags! Louis Vuitton, Gucci, Prada. Direct from factory. Promotion ends tonight, shop now!",
        "Subject: Upgrade your stamina and performance today! All natural herbal supplements. Buy 1 get 1 free. Order now before stock runs out!",
        "Subject: Cheap Software Deals! Get Microsoft Office 2023 for only $29. Windows 11 Pro for $19. Original license keys, instant download.",
        
        # General Junk / Phishing / Scams
        "Subject: You won a $1,000 Amazon Gift Card! Congratulations! You are today's lucky visitor. Click here to answer 3 quick questions and claim your reward.",
        "Subject: Urgent Business Proposal. Dear Sir/Madam, I am a manager at a bank and have a business proposal of $25 Million USD for you. Please reply if interested.",
        "Subject: Hot singles in your area want to meet you! Click here to create a free profile and start chatting with local girls tonight. 100% free signup.",
        "Subject: Act Now! Free iPhone 15 Pro Max inside. You have been selected to receive a free smartphone. Just pay $1 for shipping. Claim now at http://free-phone-deal.com"
    ]

    # Let's add more spam variations to have about 50 spam emails
    more_spam = [
        "Subject: Reset your online banking passcode. We detected a suspicious login attempt from Russia. Click here to confirm your details and reset your passcode.",
        "Subject: Earn money by scanning receipts! Download our app today and earn $50 sign up bonus. Use code CASH50 to claim.",
        "Subject: Lose 10 lbs in 1 week! No diet, no exercise. Try our revolutionary keto drops today. Click to order.",
        "Subject: Work from home job opening. We are hiring remote data entry clerks. Earn $35/hour. Flexibility to set your own hours. Apply today at http://remote-career-opportunities.net",
        "Subject: Congratulations! Your email has won. You have been selected as the grand prize winner of a luxury cruise to the Bahamas. Fill out the claim form now.",
        "Subject: Increase website traffic by 500%! Professional SEO services. Guarantee first page ranking on Google within 30 days. Contact us for a free quote.",
        "Subject: Clearance Sale: All electronics must go! Up to 85% off TVs, laptops, headphones. Limited stock, first come first served.",
        "Subject: Stop paying too much for your mortgage! Refinance now and save up to $400 a month. Quick online approval, low rates.",
        "Subject: Urgent: Security breach detected in your cloud storage. Your files may be exposed. Click here to secure your files and reset credentials.",
        "Subject: Double your investment in 30 days! Peer-to-peer lending platform with guaranteed high returns. Register today and get a $100 deposit bonus.",
        "Subject: Save on your utility bills! Install our energy saving device and reduce your electricity bill by 50%. Certified and approved.",
        "Subject: You have outstanding invoices! Your company name has been flagged for non-payment. Please download the attached PDF invoice immediately to avoid legal action.",
        "Subject: Access block alert! Your email storage has run out. You will not receive new emails. Upgrade your account now at http://storage-quota-reset.com",
        "Subject: Exclusive VIP Casino Invitation. Get 200 free spins and a 100% deposit match bonus at Spin Palace Casino. Join today!",
        "Subject: Protect your family with affordable life insurance! Policies starting from $1 a day. Get a free quote online in 2 minutes.",
        "Subject: Get a university degree online! No exams, no classes. Bachelor, Master, PhD based on your experience. 100% verified.",
        "Subject: Claim your unclaimed funds. The government has unclaimed assets in your name. Click here to search database and claim your money.",
        "Subject: Looking for a side hustle? Earn extra income by testing products. We send you free items, you write reviews. Sign up now.",
        "Subject: Phishing Simulation Test - Reset password. (Just kidding, but this looks like one): Reset your office credentials immediately due to server migration.",
        "Subject: Win a luxury watch! Raffle tickets are only $5. Buy now for a chance to win a brand new Rolex Submariner. Drawing on Sunday.",
        "Subject: Debt relief help is here! Reduce your credit card debt by up to 50%. Call our hotline or click here for a free evaluation.",
        "Subject: Eliminate wrinkles instantly! Clinical strength anti-aging cream. Free trial bottle, just pay shipping. Order now."
    ]
    spam_emails.extend(more_spam)

    # Combine into dataframe
    for email in ham_emails:
        data.append({"text": email, "label": "ham"})
    for email in spam_emails:
        data.append({"text": email, "label": "spam"})

    df = pd.DataFrame(data)
    
    # Save directory setup
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/spam_dataset.csv", index=False)
    print(f"Generated dataset with {len(df)} emails (Ham: {len(ham_emails)}, Spam: {len(spam_emails)})")

if __name__ == "__main__":
    generate_dataset()
